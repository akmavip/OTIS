"""Run a real, structured visual request on the installed studio model using two generated cards."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import tempfile
import time
import re

from PIL import Image, ImageDraw

from otis_culling.core import PhotoAsset, PhotoDecision
from otis_culling.engine import PhotoAnalysis
from otis_culling.culling.vision_review import LocalOllama, MODEL, adjudicate, context_for
from otis_culling.sources.fingerprints import capture_source_fingerprints


def fixture_checks(reply):
    words = {key: " ".join(e["observation"] for e in reply["evidence"] if e["frame"] == key).casefold()
             for key in ("A","B")}
    return {
        "A_is_red_left": bool(re.search(r"red|đỏ|红", words["A"]) and re.search(r"left|trái|左", words["A"])),
        "B_is_blue_right": bool(re.search(r"blue|xanh|蓝", words["B"]) and re.search(r"right|phải|右", words["B"])),
        "keeps_distinct_variants": reply["same_scene"] is True and reply["interchangeable"] is False
                                   and reply["action"] == "keep_variants",
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    client = LocalOllama()
    digest = client.ready()
    with tempfile.TemporaryDirectory() as folder:
        records = []
        for ident, color, xpos in (("A", "red", 60), ("B", "blue", 220)):
            path = Path(folder) / (ident+".jpg")
            image = Image.new("RGB", (400, 240), "#eeeeee")
            draw = ImageDraw.Draw(image)
            draw.ellipse((xpos, 60, xpos+100, 160), fill=color)
            image.save(path)
            asset = PhotoAsset(ident, path, path.parent, path.name)
            records.append(PhotoAnalysis(asset, PhotoDecision(ident), source_fingerprints=capture_source_fingerprints([path])))
        packet, images = context_for(records, "S", "Hai khung đồ họa trong một cảnh. So màu, vị trí hình tròn; mô tả bằng chứng cho mỗi ảnh.")
        start = time.monotonic()
        result = client.infer(packet, images)
        elapsed = round(time.monotonic()-start, 2)
    real = {"model": MODEL, "digest": digest, "num_ctx":4096, "seconds":elapsed, "images":len(images),
            "sent_sheets":max((t["sheet"] for t in packet.get("sheet_tiles", [])),default=len(images)),
            "fixture":"two generated red/blue circle cards, no customer images","validated_reply":result,
            "fixture_checks":fixture_checks(result), "auto_outcome":adjudicate(records,packet,result,"AUTO"),
            "effective_keep":[r.decision.is_kept for r in records]}
    if args.output:
        args.output.write_text(json.dumps(real,ensure_ascii=False,indent=2), encoding="utf-8")
    print(json.dumps(real,ensure_ascii=True))
    if not all(real["fixture_checks"].values()):
        raise SystemExit("The structured response did not meet every visual fixture expectation.")


if __name__ == "__main__":
    main()
