"""Bounded local vision review. Responses are advisory outside independently confirmed sets."""
from __future__ import annotations

from base64 import b64decode, b64encode
from collections import Counter
import http.client
from io import BytesIO
import json

from PIL import Image, ImageDraw

from .merge_review import faces, pixel_box, read_upright, valid_rect
from ..sources.fingerprints import capture_source_fingerprints

MODEL = "qwen3-vl:4b"
CONFLICT = {"AWAY_FROM_CAMERA", "FACE_NOT_VISIBLE", "FACE_REGION_UNCERTAIN", "POSSIBLE_OUTSIDER",
            "EYE_UNCERTAIN", "HEAD_DOWN_EYE"}
ACTIONS = ("keep_variants", "collapse", "review", "merge")
PROMPT = """Bạn hỗ trợ nhiếp ảnh gia chọn ảnh giao khách. Đối chiếu ảnh toàn và crop theo đúng thứ tự images.
Áp dụng thể loại và chỉ dẫn studio. So cử chỉ, mắt, nét mặt, hướng nhìn, che khuất và người nền.
Chỉ mô tả chi tiết nhìn thấy trong evidence. Tách riêng suy đoán vào intent_hypothesis. Mỗi evidence
ghi frame, person, region, observation. Dùng nguyên mã từ context, giá trị null cho person của frame.
Thiếu ảnh hoặc crop thì action=review và nêu needs_crop. Hai ảnh bù lỗi mặt có thể đề xuất merge_sources.
Quan sát chi tiết và vị trí chủ thể trước khi quyết định. Cùng cảnh có thể có nhiều biến thể.
Chỉ đề xuất action=collapse cho bộ đã được OTIS đối chiếu độc lập (confirmed_set=true), interchangeable=true. Nếu cùng cảnh nhưng khác biệt nhìn thấy đáng giữ,
interchangeable=false và action=keep_variants. Nếu có cặp cho mặt thật sự, action=merge. Khi chưa chắc, action=review.
Tôn trọng lựa chọn khóa. Trả đúng một JSON.
Mỗi ảnh đúng một lần trong frames. Mỗi ảnh chỉ cần một observation ngắn (tối đa 12 từ). Nếu đủ ảnh,
needs_crop và merge_sources là []. intent_hypothesis ngắn hoặc rỗng. Không diễn giải dài."""

def schema(packet=None):
    s = {"type": "string"}
    nullable = {"type": ["string", "null"]}
    def obj(properties):
        return {"type": "object", "properties": properties, "required": list(properties), "additionalProperties": False}
    def array(item, maximum):
        return {"type": "array", "items": item, "maxItems": maximum}
    roi = dict(frame=s, person=nullable, region=s)
    frame_ids = [f["id"] for f in packet["frames"]] if packet else []
    frame_ref = {"enum": frame_ids} if frame_ids else s
    roi["frame"] = frame_ref
    if packet:
        regions = [item for f in packet["frames"] for item in f["regions"]]
        roi["region"] = {"enum": sorted({item["region"] for item in regions})}
        roi["person"] = {"enum": [None] + sorted({item["person"] for item in regions if item["person"]})}
    short_text = {"type": "string", "maxLength": 100}
    base = obj(dict(scene_id={"enum": [packet["scene_id"]]} if packet else s,
                    frames={"enum":[frame_ids]} if packet else array(frame_ref, 4), same_scene={"type": ["boolean", "null"]},
                    interchangeable={"type": ["boolean", "null"]}, action={"enum": list(ACTIONS)},
                    evidence=array(obj(dict(**roi, observation=short_text)), 4), needs_crop=array(obj(roi), 3),
                    merge_sources=array(obj(dict(base=frame_ref, donor=frame_ref, person=s)), 3), intent_hypothesis=short_text))

    if not packet:
        return base
    # Couple each action to its semantics inside the generation grammar. The local
    # validator independently checks these invariants before anything is recorded.
    variants = []
    frames = packet["frames"]
    face_frames = Counter(person for frame in frames for person in
                          {r["person"] for r in frame["regions"] if r["person"] and r["region"] == "face"})
    shared_face = any(n >= 2 for n in face_frames.values())
    for action in ACTIONS:
        if action == "collapse" and not packet.get("confirmed_set"):
            continue
        if action == "merge" and not shared_face:
            continue
        props = base["properties"]
        # Describe the visible fields before choosing the action in the generated JSON.
        order = ("scene_id", "frames", "evidence", "same_scene", "interchangeable", "action",
                 "needs_crop", "merge_sources", "intent_hypothesis")
        fields = {key:props[key] for key in order}
        fields["action"] = {"enum":[action]}
        if action != "review":
            fields["same_scene"] = {"enum":[True]}
            fields["interchangeable"] = {"enum":[action == "collapse"]}
            fields["evidence"] = {**fields["evidence"], "minItems":1}
        fields["merge_sources"] = ({**fields["merge_sources"], "minItems":1}
                                    if action == "merge" else {"enum":[[]]})
        variants.append(obj(fields))
    return {"oneOf":variants}


def region_map(record):
    found = {(None, "frame"): [0, 0, 1, 1]}
    ordered = record.face_evidence.get("face_observations", ())
    def pid(face):
        return (face.get("scene_person_id") if face.get("match_confidence") == "HIGH" else None) or (
            record.asset.asset_id + "/" + str(face.get("face_id")))
    for face in faces(record).values():
        person = pid(face)
        found[(person, "face")] = face["face_region"]
        for name, rect in {**face.get("eye_regions", {}), **face.get("region_boxes", {})}.items():
            if valid_rect(rect):
                found[(person, name if name not in ("left", "right") else name+"_eye")] = rect
    people = record.quality_evidence.get("variant_observation", {}).get("people", [])
    for idx, body in enumerate(people):
        ix = body.get("face_index")
        person = (pid(ordered[ix]) if type(ix) == int and 0 <= ix < len(ordered)
                  else f"{record.asset.asset_id}/body-{idx}")
        if valid_rect(body.get("region")):
            found[(person, "body")] = body["region"]
        for side, hand in body.get("hands", {}).items():
            if side in ("left", "right") and valid_rect(hand.get("region")):
                found[(person, side+"_hand")] = hand["region"]
    return found


def _encoded(image, side):
    image = image.copy()
    image.thumbnail((side, side), Image.Resampling.LANCZOS)
    stream = BytesIO()
    image.save(stream, "JPEG", quality=82)
    return b64encode(stream.getvalue()).decode("ascii")


def context_for(rows, scene_id, instructions="", *, requested=()):
    if not (2 <= len(rows) <= 4) or len({r.asset.asset_id for r in rows}) != len(rows):
        raise ValueError("Mỗi lượt cần 2–4 ảnh khác nhau trong một cảnh.")
    relations = [r.quality_evidence.get("burst_v3", {}) for r in rows]
    locks = [r.decision.override for r in rows]
    confirmed_set = bool(relations[0].get("set_id") and all(
        rel.get("state") == "CONFIRMED" and rel.get("set_id") == relations[0].get("set_id") for rel in relations)
        and not any(r.quality_evidence.get("merge_protected") for r in rows)
        and locks.count(True) <= 1 and any(v is not False for v in locks))
    packet = {"scene_id": scene_id, "confirmed_set": confirmed_set, "instructions": str(instructions)[:1200], "frames": [], "images": []}
    blobs = []
    for row in rows:
        key = row.asset.asset_id
        boxes = region_map(row)
        relation = row.quality_evidence.get("burst_v3", {})
        if row.status != "OK" or relation.get("scene_id", scene_id) != scene_id:
            raise ValueError("Ảnh không còn trong cảnh đang duyệt.")
        specific = [(c["person"], c["region"]) for c in requested if c["frame"] == key]
        target = relation.get("region")
        priority = sorted((k for k in boxes if k[1] != "frame"),
                          key=lambda k: (k not in specific, k[1] != target,
                                         k[1] not in ("left_hand", "right_hand", "left_eye", "right_eye"),
                                         str(k[0]), k[1]))
        chosen = priority[:3 if specific else 2]
        if not specific and len(chosen) == 2 and chosen[0][1] == chosen[1][1]:
            alt = next((k for k in priority if k[0] == chosen[0][0] and k[1] != chosen[0][1]), None)
            if alt:
                chosen[-1] = alt
        expected = row.source_fingerprints.get(str(row.asset.path), {}).get("sha256")
        if not expected:
            raise ValueError("Thiếu dấu vân tay nguồn. Phân tích lại trước khi gọi AI.")
        before = capture_source_fingerprints((row.asset.path,))
        if before[str(row.asset.path)]["sha256"] != expected:
            raise ValueError("Nguồn đã đổi. Phân tích lại trước khi gọi AI.")
        image = read_upright(row, [boxes[k] for k in chosen])
        after = row.asset.path.stat()
        if (after.st_size, after.st_mtime_ns) != (before[str(row.asset.path)]["size_bytes"],
                                                 before[str(row.asset.path)]["mtime_ns"]):
            raise ValueError("Nguồn đổi khi đọc ảnh.")
        accessible = []
        for (person, region), box in boxes.items():
            px = [round(box[2]*image.width), round(box[3]*image.height)]
            accessible.append(dict(person=person, region=region, box=box, pixels=px,
                                   adequate=min(px) >= (12 if region.endswith("eye") else 32),
                                   crop=(person, region) in chosen))
        facts = [{k: f.get(k) for k in ("scene_person_id", "face_id", "match_confidence", "eye_status",
                 "head_direction", "eye_gaze", "significance", "visibility", "normalized_face_blur")}
                 for f in faces(row).values()]
        frame = dict(id=key, intent=row.quality_evidence.get("subject_policy", {}).get("intent", "NATURAL"),
                     manual_keep=row.decision.override, revision=row.decision.revision, machine_rank=row.decision.machine_rank,
                     machine_keep=row.decision.auto_keep, protected=bool(row.quality_evidence.get("merge_protected")),
                     issues=sorted(row.decision.issues), local_state=relation.get("state", "LEGACY"),
                     local_reason=relation.get("reason", ""), observations=facts, regions=accessible)
        packet["frames"].append(frame)
        for person, region in [(None, "frame"), *chosen]:
            tile = image if region == "frame" else image.crop(pixel_box(image, boxes[(person, region)]))
            side = (1600 if specific else 960) if region == "frame" else (640 if specific else 320)
            blobs.append(_encoded(tile, side))
            packet["images"].append(dict(frame=key, person=person, region=region))
    return packet, blobs


def comparison_sheets(packet, images):
    """Two frames per sheet keep Qwen's minimum 1,024 visual tokens per input bounded."""
    if len(images) != len(packet["images"]):
        raise ValueError("Thiếu ảnh hoặc crop trong lượt so.")
    grouped = {frame["id"]: [] for frame in packet["frames"]}
    for meta, data in zip(packet["images"], images):
        grouped[meta["frame"]].append((meta, data))
    encoded, legend = [], []
    frames = list(grouped)
    for start in range(0, len(frames), 2):
        pair = frames[start:start+2]
        has_crops = any(len(grouped[key]) > 1 for key in pair)
        tile_w, thumb_h = 640, 370
        board = Image.new("RGB", (len(pair)*tile_w, thumb_h + (224 if has_crops else 26)), "#242729")
        draw = ImageDraw.Draw(board)
        for col, key in enumerate(pair):
            tiles = grouped[key]
            for j, (info, data) in enumerate(tiles):
                label = f"F{start+col+1}" if j == 0 else f"F{start+col+1}.{j}"
                if j == 0:
                    x, y, w, h = col*tile_w, 0, tile_w, thumb_h
                else:
                    w = tile_w // (len(tiles)-1)
                    x, y, h = col*tile_w + (j-1)*w, thumb_h+24, 170
                with Image.open(BytesIO(b64decode(data, validate=True))) as original:
                    thumb = original.convert("RGB")
                thumb.thumbnail((w-6,h-4), Image.Resampling.LANCZOS)
                board.paste(thumb, (x+(w-thumb.width)//2, y+(h-thumb.height)//2))
                draw.text((x+5,y+h+1),label,fill="white")
                legend.append({"sheet":len(encoded)+1, "tile":label, **info})
        encoded.append(_encoded(board, max(board.size)))
    return encoded, legend


class LocalOllama:
    """Numeric loopback, fixed installed model, no redirects/proxies or pull calls."""
    def __init__(self, port=11434):
        self.port = port

    def _request(self, method, route, body=None, *, timeout):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=timeout)
        try:
            payload = json.dumps(body, ensure_ascii=False, allow_nan=False).encode() if body is not None else None
            conn.request(method, route, body=payload, headers={"Content-Type": "application/json"})
            response = conn.getresponse()
            if response.status != 200:
                raise ValueError(f"Ollama trả HTTP {response.status}. Kiểm tra model {MODEL} trên máy.")
            data = response.read(1024*1024+1)
            if len(data) > 1024*1024:
                raise ValueError("Kết quả AI vượt giới hạn.")
            obj = json.loads(data)
            if not isinstance(obj, dict):
                raise ValueError("Ollama trả kết quả không hợp lệ.")
            return obj
        finally:
            conn.close()

    def ready(self):
        tags = self._request("GET", "/api/tags", timeout=3)
        model = next((m for m in tags.get("models", []) if m.get("name") == MODEL), None)
        if not model or not model.get("digest"):
            raise ValueError(f"Chưa có {MODEL} trong Ollama cục bộ.")
        info = self._request("POST", "/api/show", {"model": MODEL}, timeout=8)
        if info.get("remote_model") or info.get("remote_host") or "vision" not in info.get("capabilities", []):
            raise ValueError("Cần bản model vision đã cài tại máy.")
        return model["digest"]

    def infer(self, packet, images):
        sheets, packet["sheet_tiles"] = comparison_sheets(packet, images)
        # The pinned thinking model can exhaust a chat budget before emitting JSON.
        # Raw generate constrains the first output token. Supply Ollama's own Qwen image
        # markers and chat delimiters, isolating studio text from those delimiters.
        data = json.dumps(packet, ensure_ascii=False)
        data = data.replace("<", "\\u003c").replace(">", "\\u003e").replace("[img-", "\\u005bimg-")
        markers = "".join(f"[img-{i}]" for i in range(len(sheets)))
        instruction = PROMPT + "\nẢnh gửi dạng bảng. Đọc nhãn F từ sheet_tiles để đối chiếu."
        prompt = (f"<|im_start|>user\n{markers}{instruction}\n{data}<|im_end|>\n"
                  "<|im_start|>assistant\n<think>\n\n</think>\n\n")
        body = {"model": MODEL, "stream": False, "raw": True, "format": schema(packet), "keep_alive": "2m",
                "options": {"temperature": 0, "seed": 7, "num_predict": 768, "num_ctx": 4096},
                "prompt": prompt, "images": sheets}
        result = self._request("POST", "/api/generate", body, timeout=300)
        if result.get("done") is not True or result.get("done_reason") == "length":
            raise ValueError("Model chưa trả hết kết quả.")
        message = result.get("response")
        if not isinstance(message, str):
            raise ValueError("Thiếu nội dung JSON từ model.")
        return validate_reply(json.loads(message), packet)


class VisionConflict(ValueError):
    """All references were validated, but the requested action contradicts the observations."""
    def __init__(self, reply):
        super().__init__("Hành động AI mâu thuẫn với dữ kiện hoặc trạng thái cặp ảnh. Cần duyệt tay.")
        self.reply = reply


def validate_reply(reply, packet):
    def fail():
        raise ValueError("Kết quả AI chứa mã, vùng, hoặc bằng chứng không hợp lệ.")
    if not isinstance(reply, dict) or set(reply) != set(schema()["properties"]):
        fail()
    frame_ids = [r["id"] for r in packet["frames"]]
    if (reply["scene_id"] != packet["scene_id"] or reply["frames"] != frame_ids or
            reply["action"] not in ACTIONS or not isinstance(reply["intent_hypothesis"], str) or
            len(reply["intent_hypothesis"]) > 1200 or any(type(reply[k]) not in (bool, type(None))
            for k in ("same_scene", "interchangeable"))):
        fail()
    allowed = {(r["id"], reg["person"], reg["region"]): reg for r in packet["frames"] for reg in r["regions"]}
    for key in ("needs_crop", "evidence", "merge_sources"):
        if not isinstance(reply[key], list) or len(reply[key]) > 36:
            fail()
        for item in reply[key]:
            if not isinstance(item, dict):
                fail()
            if key == "merge_sources":
                if (set(item) != {"base", "donor", "person"} or not all(isinstance(v, str) for v in item.values())
                        or item["base"] == item["donor"] or not all(
                        (item[name], item["person"], "face") in allowed for name in ("base", "donor"))):
                    fail()
            else:
                required = {"frame", "person", "region"} | ({"observation"} if key == "evidence" else set())
                if (set(item) != required or not isinstance(item["frame"], str)
                        or type(item["person"]) not in (str, type(None)) or not isinstance(item["region"], str)
                        or (item["frame"], item["person"], item["region"]) not in allowed):
                    fail()
                if key == "evidence" and (not isinstance(item["observation"], str) or
                                          not 1 <= len(item["observation"].strip()) <= 500):
                    fail()
    a = reply["action"]
    if a != "review" and (not reply["evidence"] or reply["same_scene"] is not True):
        raise VisionConflict(reply)
    if (a == "collapse" and reply["interchangeable"] is not True or
            a in ("keep_variants", "merge") and reply["interchangeable"] is not False or
            (a == "merge") != bool(reply["merge_sources"])):
        raise VisionConflict(reply)
    return reply


def adjudicate(rows, packet, reply, mode):
    from .variants import compare_variants
    from itertools import combinations
    states = {compare_variants(a, b).state for a, b in combinations(rows, 2)}
    outcome = "REVIEW"
    local = [r.quality_evidence.get("burst_v3", {}) for r in rows]
    action = reply["action"]
    cited = {(x["frame"], x["person"], x["region"]) for x in reply["evidence"]}
    evidence_ok = ({r["id"] for r in packet["frames"]} == {t[0] for t in cited}
                   and all(reg["adequate"] and (reg["region"] == "frame" or reg["crop"])
                           for f in packet["frames"] for reg in f["regions"]
                           if (f["id"], reg["person"], reg["region"]) in cited))
    locks = [r.decision.override for r in rows]
    conflict = ((action == "collapse" and (locks.count(True) > 1 or all(v is False for v in locks)))
                or (action in ("keep_variants", "merge") and False in locks))
    if evidence_ok and not conflict and not reply["needs_crop"] and mode == "AUTO":
        if (action == "collapse" and states == {"CONFIRMED"} and
                all(rel.get("set_id") and rel["set_id"] == local[0].get("set_id") for rel in local) and
                not any(r.quality_evidence.get("merge_protected") for r in rows)):
            outcome = "CONFIRMED"
        elif (action == "keep_variants" and states == {"VARIANT"} and
              all(rel.get("scene_id") == packet["scene_id"] for rel in local) and
              not any(r.decision.issues & {"BLUR", "EYES_CLOSED", "UNREADABLE"} for r in rows)):
            outcome = "VARIANT"
        elif action == "merge":
            plan = next((r.quality_evidence.get("merge_plan_v3") for r in rows if r.quality_evidence.get("merge_plan_v3")), {})
            if all(m["base"] == plan.get("base") and any(
                    p["donor"] == m["donor"] and p["person"] == m["person"]
                    for p in plan.get("assignments", ())) for m in reply["merge_sources"]):
                outcome = "PROTECTED"
    return outcome


def conflict_pairs(rows):
    """One measured comparison partner per ambiguous frame; bounded by scene size."""
    by_id = {r.asset.asset_id: r for r in rows}
    ordered = sorted(rows, key=lambda r: (r.asset.captured_at, r.asset.asset_id))
    seen = set()
    for i, r in enumerate(ordered):
        rel = r.quality_evidence.get("burst_v3", {})
        if rel.get("state") != "REVIEW" and not r.decision.issues.intersection(CONFLICT):
            continue
        other = by_id.get(rel.get("peer_id"))
        if (not other or other is r) and len(ordered) > 1:
            other = ordered[i+1] if i+1 < len(ordered) else ordered[i-1]
        if other and other is not r:
            pair = tuple(sorted((r.asset.asset_id, other.asset.asset_id)))
            if pair not in seen:
                seen.add(pair)
                yield pair


def init_db(db):
    db.execute("""CREATE TABLE IF NOT EXISTS vision_review_options (
               id INTEGER PRIMARY KEY CHECK(id=1),mode TEXT NOT NULL,instructions TEXT NOT NULL)""")
    db.execute("""CREATE TABLE IF NOT EXISTS vision_review_events (
               id INTEGER PRIMARY KEY,run_id TEXT NOT NULL REFERENCES session_catalog(run_id) ON DELETE CASCADE,
               scene TEXT NOT NULL,frames TEXT NOT NULL,mode TEXT,outcome TEXT,model_digest TEXT,
               context TEXT NOT NULL,reply TEXT NOT NULL)""")


def options(db):
    init_db(db)
    row = db.execute("SELECT mode,instructions FROM vision_review_options WHERE id=1").fetchone()
    return (row[0], row[1]) if row else ("ASSISTED", "")


def save_options(db, mode, instructions):
    if mode not in ("ASSISTED", "AUTO"):
        raise ValueError("Chế độ AI không hợp lệ.")
    init_db(db)
    db.execute("INSERT OR REPLACE INTO vision_review_options VALUES(1,?,?)", (mode, instructions[:1200]))


def log_result(catalog, run_id, scene, snapshot, mode, digest, packet, reply, outcome):
    from ..storage.transactions import atomic_write
    db = catalog.connection
    init_db(db)
    with atomic_write(db):
        for asset_id, revision in snapshot.items():
            row = db.execute("""SELECT json_extract(payload_json,'$.decision.revision') FROM run_photo_snapshots
                               WHERE run_id=? AND asset_id=?""", (run_id, asset_id)).fetchone()
            if not row or row[0] != revision:
                raise ValueError("Lựa chọn đã đổi trong lúc AI chạy. Hãy so lại.")
        return db.execute("INSERT INTO vision_review_events(run_id,scene,frames,mode,outcome,model_digest,context,reply) "
                          "VALUES(?,?,?,?,?,?,?,?)", (run_id, scene, json.dumps(list(snapshot)), mode, outcome,
                          digest, json.dumps(packet, ensure_ascii=False), json.dumps(reply,ensure_ascii=False))).lastrowid


def last_result(db, run_id, pair):
    init_db(db)
    return db.execute("SELECT * FROM vision_review_events WHERE run_id=? AND frames=? ORDER BY id DESC LIMIT 1",
                      (run_id, json.dumps(list(pair)))).fetchone()


def undo_result(db, run_id, event_id):
    init_db(db)
    return db.execute("DELETE FROM vision_review_events WHERE run_id=? AND id=?", (run_id, event_id)).rowcount


def commit_reply(catalog, run_id, scene, rows, snapshot, mode, digest, packet, reply, outcome):
    """Apply only locally corroborated, usable single variants. Confirmed sets keep their ranker."""
    from copy import deepcopy
    from ..storage.transactions import atomic_write
    db = catalog.connection
    staged = []
    with atomic_write(db):
        event = log_result(catalog, run_id, scene, snapshot, mode, digest, packet, reply, outcome)
        if outcome != "VARIANT" or mode != "AUTO":
            return event, staged
        for record in rows:
            rel = record.quality_evidence.get("burst_v3", {})
            if (record.status != "OK" or record.decision.override is not None or record.decision.auto_keep
                    or rel.get("scene_id") != scene or rel.get("set_id") or
                    record.decision.issues & {"BLUR", "EYES_CLOSED", "UNREADABLE"}):
                continue
            changed = deepcopy(record)
            changed.quality_evidence["vision_keep_v3"] = {"event":event, "prior":False}
            changed.decision.auto_keep = True
            changed.decision.revision += 1
            staged.append(changed)
        catalog.update_decisions(run_id, staged, expected_revisions=snapshot, persist_analysis=True)
    return event, staged


def undo_reply(catalog, run_id, event_id, rows):
    from copy import deepcopy
    from ..storage.transactions import atomic_write
    staged = []
    with atomic_write(catalog.connection):
        event = catalog.connection.execute("SELECT frames FROM vision_review_events WHERE run_id=? AND id=?",
                                           (run_id, event_id)).fetchone()
        current = {r.asset.asset_id: r for r in rows}
        if not event or set(json.loads(event[0])) != current.keys():
            raise ValueError("Kết quả AI đã thay đổi.")
        for asset_id, rec in current.items():
            saved = catalog.connection.execute(
                "SELECT json_extract(payload_json,'$.decision.revision') FROM run_photo_snapshots "
                "WHERE run_id=? AND asset_id=?", (run_id, asset_id)).fetchone()
            if not saved or saved[0] != rec.decision.revision:
                raise ValueError("Phiên đã có thay đổi. Mở lại lịch sử trước khi hoàn tác.")
        undo_result(catalog.connection, run_id, event_id)
        for record in rows:
            receipt = record.quality_evidence.get("vision_keep_v3", {})
            if receipt.get("event") != event_id:
                continue
            changed = deepcopy(record)
            changed.quality_evidence.pop("vision_keep_v3", None)
            rel = changed.quality_evidence.get("burst_v3", {})
            if not rel.get("set_id") and not changed.quality_evidence.get("merge_protected"):
                changed.decision.auto_keep = receipt["prior"]
            changed.decision.revision += 1
            staged.append(changed)
        catalog.update_decisions(run_id, staged, expected_revisions={r.asset.asset_id:r.decision.revision for r in rows},
                                 persist_analysis=True)
    return staged
