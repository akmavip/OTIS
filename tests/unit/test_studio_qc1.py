"""Studio QC1 policies, without a Qt application or owner preferences."""


def test_filename_order():
    from bisect import bisect_left
    from copy import deepcopy
    from pathlib import Path

    from otis_culling.core import PhotoAsset, PhotoDecision
    from otis_culling.desktop.gallery_order import filename_key, gallery_rows, review_ids
    from otis_culling.desktop.review_order import next_unresolved_id, review_order
    from otis_culling.engine import PhotoAnalysis

    def photo(aid, name, when=0, state="REVIEW"):
        root = Path("synthetic")
        asset = PhotoAsset(aid, root / name, root, name, captured_at=when)
        return PhotoAnalysis(asset, PhotoDecision(aid), workflow_version=3,
                             quality_evidence={"burst_v3": {"state": state}})

    rows = [photo("rep", "B/frame10.jpg", 1), photo("other", "A/Z1.jpg", 2),
            photo("dup", "A/frame2.JPG", 5), photo("middle", "A/frame3.jpg", 3)]
    rows[2].quality_evidence["burst_v3"]["representative_id"] = "rep"
    rows[0].quality_evidence["merge_plan_v3"] = {"base": "rep", "assignments": [{"donor": "other"}]}
    original = deepcopy(rows)
    assert review_order(rows)[0][0].asset.asset_id == "rep"
    album = sorted(range(len(rows)), key=lambda i: filename_key(rows[i]))
    assert album == [2, 3, 0, 1]
    visible, context = gallery_rows(rows, album, lambda r: r is rows[0],
                                    with_context=True, excluded=lambda r: r is rows[1])
    assert visible == [2, 0] and context == {"dup"}
    assert gallery_rows(rows, album, lambda r: r is not rows[3], with_context=False,
                        excluded=lambda r: False) == ([2, 0, 1], set())
    assert rows == original

    same = [photo("z", "A/IMG2.jpg"), photo("a", "a/img2.JPG"), photo("raw", "a/IMG2.arw"),
            photo("folder", "B/IMG2.jpg"), photo("first", "Z/ABC99.jpg"),
            photo("ten", "A/img2_10.jpg"), photo("two", "A/img2_2.jpg")]
    for row in same:
        row.status = "PENDING"
    expected = ["first", "raw", "a", "z", "folder", "two", "ten"]
    assert [r.asset.asset_id for r in sorted(reversed(same), key=filename_key)] == expected
    late = photo("late", "A/frame0007.jpg")
    assert bisect_left(album, filename_key(late), key=lambda i: filename_key(rows[i])) == 2
    queue = tuple(review_ids(rows[i] for i in album))
    assert queue == ("dup", "middle", "rep", "other")
    lookup = {r.asset.asset_id: r for r in rows}
    rows[2].decision.set_manual(True)
    rows[3].decision.set_manual(False)
    assert next_unresolved_id(queue, "dup", lookup.get) == "rep"
    assert next_unresolved_id(queue, "other", lookup.get) is None
    rows[0].quality_evidence["burst_v3"]["state"] = "PROVISIONAL"
    assert list(review_ids(rows[i] for i in album)) == ["other"]


def test_tag_priority():
    from otis_culling.desktop.issue_presentation import IssueBadge, issue_badges
    from otis_culling.desktop.card_tags import ordered_tags, pack_tags

    signs = issue_badges({
        "KEEP_BUDGET_RESERVE", "DUPLICATE", "EYES_CLOSED", "BLUR", "VARIANT",
        "MANUAL_KEEP", "UNREADABLE", "FACE_REGION_UNCERTAIN", "DARK_IMAGE", "REJECTED",
    })
    tags = ordered_tags(signs, manual=True, relation="Khác nét mặt", variant=True)
    assert [tag.code for tag in tags] == [
        "MANUAL_KEEP", "UNREADABLE", "EYES_CLOSED", "BLUR", "FACE_REGION_UNCERTAIN",
        "DARK_IMAGE", "DUPLICATE", "VARIANT", "POSE", "KEEP_BUDGET_RESERVE",
    ]
    assert tags[2].color == "#EF5350" and tags[6].color == "#F2C94C"
    assert tags[-1].label.casefold() == "vượt ngân sách giữ ảnh"
    assert ordered_tags(reversed(signs), manual=True, relation="Khác nét mặt", variant=True) == tags
    assert ordered_tags([], manual=False)[0].code == "MANUAL_REJECT"
    assert ordered_tags([], relation="Bỏ · Trùng với A")[0].label == "Trùng với A"
    assert ordered_tags([], relation="Đã giữ A")[0].label == "Đã giữ A"

    def measure(text):
        return len(text) * 7

    # Only one row fits. The manual choice must stay beside the overflow.
    narrow = pack_tags(tags, 96, 120, measure)
    assert [p.badge.code for p in narrow] == ["MANUAL_KEEP", "MORE"]
    assert narrow[1].badge.compact_label == "+9"
    assert narrow[1].badge.label.splitlines() == [t.label for t in tags[1:]]
    assert narrow[0].x == 8 and narrow[0].y == 92
    assert narrow[0].x + narrow[0].width + 4 == narrow[1].x
    assert narrow[1].x + narrow[1].width <= 88

    small = [IssueBadge(str(i), "abc", "#ffffff") for i in range(7)]
    for height, count in [(120, 1), (180, 2), (240, 3)]:
        boxes = pack_tags(small, 96, height, measure)
        assert len(boxes) == 2 * count
        assert boxes[-1].badge.compact_label == f"+{8 - 2 * count}"
        assert boxes[0].y == height - 8 - (24 * count - 4)
        assert boxes[-1].y + 20 == height - 8
        assert all(box.x + box.width <= 88 for box in boxes)
    assert [p.badge for p in pack_tags(small[:2], 96, 120, measure)] == small[:2]
    assert not pack_tags([], 96, 120, measure)

    # A long first reason must not leave a row showing just the counter.
    long_reason = IssueBadge("UNREADABLE", "Không đọc được RAW", "#9C9C9C")
    overflow = pack_tags([long_reason, *small], 96, 120, measure)
    assert [box.badge.code for box in overflow] == ["UNREADABLE", "MORE"]
    assert overflow[0].width == 50 and overflow[1].badge.compact_label == "+7"
    assert overflow[0].badge.label == "Không đọc được RAW"


def test_sidebar_restore():
    from otis_culling.desktop.sidebar_width import SidebarWidth

    for saved in (None, "", "broken", -1, 0, "0", True, "179"):
        width = SidebarWidth(saved)
        assert [width.resolve(w) for w in (939, 940, 1179, 1180, 1389, 1390)] == [
            164, 206, 206, 222, 222, 242,
        ]

    width = SidebarWidth("510")
    assert width.resolve(800) == 320
    assert width.resolve(1600) == 510
    width.drag(900, 1003)
    assert width.preferred == 401
    assert SidebarWidth(width.preferred).resolve(1600) == 401
    width.drag(70, 800)
    assert width.resolve(800) == 180
    width.reset()
    assert width.resolve(800) == 164
    assert width.resolve(1600) == 242


def test_action_availability():
    from otis_culling.desktop.gallery_action_policy import actions_available

    history, live, conflict = object(), object(), object()
    for workers in ([], [history], [live], [history, live]):
        assert actions_available(workers, (history, live), blocked=False)
        assert not actions_available(workers, (history, live), blocked=True)
        assert not actions_available([*workers, conflict], (history, live), blocked=False)
    assert not actions_available([history], (), blocked=False)


def test_refilter_anchor():
    from pathlib import Path
    from types import SimpleNamespace
    from otis_culling.desktop.gallery_action_policy import nearest_asset

    def asset(name):
        return SimpleNamespace(path=Path(name), asset_id=name, relative_path=name)

    visible = [asset("A10.jpg"), asset("B8.jpg"), asset("A2.jpg")]
    assert nearest_asset(asset("a8.ARW"), visible) == "A10.jpg"
    assert nearest_asset(asset("A3.jpg"), visible) == "A2.jpg"
    assert nearest_asset(asset("A2.ARW"), visible) == "A2.jpg"
    assert nearest_asset(asset("A2.ARW"), []) is None


def test_copy_scope():
    from types import SimpleNamespace
    import pytest
    from otis_culling.core import PhotoDecision
    from otis_culling.desktop.gallery_action_policy import validate_keep_scope

    def row(key):
        return SimpleNamespace(asset=SimpleNamespace(asset_id=key), status="OK",
                               workflow_version=3, quality_evidence={}, decision=PhotoDecision(key, override=True))

    original, changed = [row("a")], [row("b")]
    args = dict(expected_ids={"a"}, excluded=frozenset(), current_excluded=frozenset(),
                stale=lambda r: False)
    validate_keep_scope(original, original, **args)
    for catalog, gallery in ((original, changed), (changed, original)):
        with pytest.raises(ValueError):
            validate_keep_scope(catalog, gallery, **args)
    with pytest.raises(ValueError):
        validate_keep_scope(original, original, **{**args, "current_excluded": {"BLUR"}})
    with pytest.raises(ValueError):
        validate_keep_scope(original, original, **{**args, "stale": lambda r: True})


def test_pending_and_resume(tmp_path):
    from hashlib import sha256
    import sqlite3
    from types import SimpleNamespace
    from otis_culling.core import PhotoAsset, PhotoDecision
    from otis_culling.desktop.progress_visibility import (
        PendingOpen, active_cards, has_checkpoint, queue_counts, show_strip,
    )
    from otis_culling.engine import PhotoAnalysis
    from otis_culling.storage.analysis_checkpoints import _encode

    pending = PendingOpen()
    pending.request("first")
    pending.request("last")
    assert pending.take(busy=True) is None
    assert pending.take(busy=False) == "last"
    assert pending.take(busy=False) is None
    pending.request("cancelled")
    pending.clear()
    assert pending.take(busy=False) is None

    assert not show_strip(running=False, scanning=False, resume=True, complete=True, summary=False)
    assert not show_strip(running=True, scanning=True, resume=True, complete=True, summary=False)
    assert show_strip(running=False, scanning=True, resume=False, complete=False, summary=False)
    assert show_strip(running=False, scanning=False, resume=True, complete=False, summary=False)
    assert show_strip(running=True, scanning=False, resume=True, complete=False, summary=False)
    assert not show_strip(running=True, scanning=False, resume=False, complete=False, summary=True)
    assert not show_strip(running=False, scanning=False, resume=False, complete=False, summary=False)

    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE folder_jobs_v1(job_id, batch_id, finished)")
    db.executemany("INSERT INTO folder_jobs_v1 VALUES(?,?,?)",
                   [(0, "old", 1), (1, "new", 1), (2, "new", 1), (3, "new", 1), (4, "new", None)])
    cards = [SimpleNamespace(ticket=SimpleNamespace(job_id=i), state=state)
             for i, state in enumerate(("DONE", "DONE", "FAILED", "CANCELLED", "INTERRUPTED"))]
    assert queue_counts(active_cards(db, cards)) == (3, 4, 75)
    assert queue_counts([cards[0]] * 200 + [cards[-1]]) == (200, 201, 99)
    assert queue_counts(active_cards(db, cards[2:])) == (2, 3, 67)
    db.execute("UPDATE folder_jobs_v1 SET finished=1")
    assert not active_cards(db, cards)
    db.close()

    path = tmp_path / "synthetic.db"
    assert not has_checkpoint(path, "run") and not path.exists()
    db = sqlite3.connect(path)
    db.execute("CREATE TABLE analysis_checkpoints(analysis_key, asset_id, payload_json, payload_sha256)")
    row = PhotoAnalysis(PhotoAsset("a", tmp_path / "a.jpg", tmp_path, "a.jpg"), PhotoDecision("a"))
    payload = _encode(row)
    db.execute("INSERT INTO analysis_checkpoints VALUES(?,?,?,?)",
               ("run", "a", payload, sha256(payload.encode()).hexdigest()))
    db.commit()
    assert has_checkpoint(path, "run") and not has_checkpoint(path, "other")
    db.execute("UPDATE analysis_checkpoints SET payload_json='invalid'")
    db.commit()
    assert not has_checkpoint(path, "run")
    db.close()


def test_save_default(tmp_path):
    from contextlib import closing
    from copy import deepcopy
    import sqlite3
    from types import SimpleNamespace
    import pytest
    from otis_culling.core import CullingSettings
    from otis_culling.desktop.profile_save import write_profile
    from otis_culling.otis_profiles import FACTORY, ProfileStore

    def open_store(db):
        return ProfileStore(db, CullingSettings(), migrate_v7_default=False,
                            ui_less_review_default=True, enable_shoot_v2=True,
                            enable_shoot_v3=True, enable_shoot_v4=True)

    path = tmp_path / "profiles.db"
    with closing(sqlite3.connect(path)) as db:
        store = open_store(db)
        initial = store.default()
        original = store.snapshot(FACTORY, "less_review")
        draft = deepcopy(original)
        draft["params"]["duplicate_sensitivity"] = 20
        identifier = write_profile(store, original, draft, "Studio", new=True, default=False)
        assert store.default() == initial
        saved = store.snapshot(identifier, "less_review")
        edited = deepcopy(saved)
        edited["params"]["duplicate_sensitivity"] = 30

        # A failed settings write must undo both the Gu edit and the default switch.
        prefs = SimpleNamespace(load_settings=CullingSettings, save_settings=lambda _: False)
        learning = prefs.load_settings().learn_preferences
        with pytest.raises(OSError):
            write_profile(store, saved, edited, "Studio", default=True, preferences=prefs,
                          saved_learning=learning, learn_preferences=not learning)
        assert store.default() == initial
        assert store.snapshot(identifier, "less_review") == saved
        write_profile(store, saved, edited, "Studio", default=True)
        assert store.snapshot(FACTORY, "less_review") == original
        with pytest.raises(ValueError):
            write_profile(store, saved, edited, "Studio", default=True)

    with closing(sqlite3.connect(path)) as db:
        store = open_store(db)
        assert store.default() == (identifier, "less_review")
        assert store.snapshot(*store.default())["params"]["duplicate_sensitivity"] == 30
        cautious = store.snapshot(FACTORY, "cautious")
        write_profile(store, cautious, cautious, cautious["name"], default=True)
        assert store.default() == (FACTORY, "cautious")
