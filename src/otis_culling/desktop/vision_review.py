"""Qt review queue. Source decoding and localhost inference stay off the UI thread."""
from __future__ import annotations

from collections import deque
from copy import deepcopy
import json
import queue
import sqlite3
import threading

from PySide6.QtCore import QObject, Qt, QTimer, Signal
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (QComboBox, QDialog, QDialogButtonBox, QHBoxLayout, QLabel,
                               QLineEdit, QListWidget, QPushButton, QVBoxLayout)

from ..culling import vision_review as vision
from .issue_presentation import decision_label
from .merge_review import frame_label, scene_groups, update_window


MODES = {"ASSISTED": "Trợ lý", "AUTO": "Auto review"}
STATES = {"REVIEW": "Cần duyệt", "VARIANT": "Giữ biến thể", "CONFIRMED": "Bộ trùng đã xác nhận",
          "PROTECTED": "Nguồn ghép đã được bảo vệ"}
ACTIONS = {"keep_variants": "Giữ biến thể", "collapse": "Thu gọn", "review": "Cần duyệt", "merge": "Ghép mặt"}


class ReviewRunner(QObject):
    changed = Signal()
    def __init__(self, window):
        super().__init__(window)
        self.window = window
        self.tasks = deque()
        self.active = None
        self.replies = queue.Queue()
        self.message = ""
        self.timer = QTimer(self)
        self.timer.setInterval(120)
        self.timer.timeout.connect(self.poll)
        self.client = vision.LocalOllama

    def stop(self):
        self.tasks.clear()
        if self.active:
            self.active["cancel"].set()
        self.message = "Đã dừng hàng đợi."
        self.changed.emit()

    def schedule(self, tasks):
        run_id = self.window._active_catalog_run_id
        if self.active and self.active["run"] != run_id:
            self.active["cancel"].set()
        self.tasks = deque(t for t in self.tasks if t[0] == run_id)
        present = {(t[0], tuple(t[2])) for t in self.tasks}
        if self.active:
            present.add((self.active["run"], self.active["pair"]))
        for task in tasks:
            token = (task[0], tuple(task[2]))
            if token not in present:
                self.tasks.append(task)
                present.add(token)
        self.start_next()

    def start_next(self):
        if self.active or not self.tasks:
            return
        run, scene, pair, mode, instructions, requested = self.tasks.popleft()
        if run != self.window._active_catalog_run_id or self.window._close_pending:
            self.tasks.clear()
            return
        rows = [deepcopy(self.window.model.find(k)) for k in pair]
        if not all(rows):
            self.tasks.clear()
            return
        cancel = threading.Event()
        self.active = dict(run=run, scene=scene, pair=tuple(pair), mode=mode, cancel=cancel,
                           revisions={r.asset.asset_id:r.decision.revision for r in rows})
        self.message = f"Đang so {rows[0].asset.path.name} và {rows[1].asset.path.name} · còn {len(self.tasks)} cặp"
        self.changed.emit()
        client = self.client()
        replies = self.replies
        def work():
            digest = None
            packet = None
            try:
                digest = client.ready()
                if cancel.is_set():
                    raise ValueError("Đã dừng.")
                packet, images = vision.context_for(rows, scene, instructions, requested=requested)
                if cancel.is_set():
                    raise ValueError("Đã dừng.")
                reply = client.infer(packet, images)
                outcome = vision.adjudicate(rows, packet, reply, mode)
                replies.put(("ok", (digest, packet, reply, outcome)))
            except vision.VisionConflict as exc:
                packet["conflict"] = str(exc)
                replies.put(("ok", (digest, packet, exc.reply, "REVIEW")))
            except (ConnectionError, TimeoutError) as exc:
                replies.put(("unavailable", f"Ollama cục bộ chưa phản hồi ({type(exc).__name__}). Hãy khởi động máy chủ Ollama cục bộ rồi thử lại."))
            except Exception as exc:
                if digest is None:
                    replies.put(("unavailable", str(exc)))
                else:
                    summary = packet or {"scene_id": scene, "frames": [{"id": k} for k in pair]}
                    summary["error"] = str(exc)[:1200]
                    reply = dict(scene_id=scene, frames=list(pair), action="review", same_scene=None,
                                 interchangeable=None, evidence=[], needs_crop=[], merge_sources=[], intent_hypothesis="")
                    replies.put(("ok", (digest, summary, reply, "REVIEW")))
        # The worker owns only immutable scene snapshots and the bounded localhost
        # connection. A closed window never waits for a model response or writes it.
        threading.Thread(target=work, daemon=True, name="OTIS-local-vision").start()
        self.timer.start()

    def poll(self):
        a = self.active
        if not a:
            self.timer.stop()
            return
        if self.window._close_pending:
            a["cancel"].set()
            self.tasks.clear()
        elif a["run"] != self.window._active_catalog_run_id:
            a["cancel"].set()
            self.tasks = deque(t for t in self.tasks if t[0] == self.window._active_catalog_run_id)
        try:
            status, result = self.replies.get_nowait()
        except queue.Empty:
            return
        self.active = None
        self.timer.stop()
        if not a["cancel"].is_set():
            if status == "unavailable":
                self.message = "Cần duyệt tay · " + result + " Model cần có trên máy: " + vision.MODEL
                self.tasks.clear()
            else:
                digest, packet, reply, outcome = result
                try:
                    rows = [self.window.model.find(k) for k in a["pair"]]
                    if not all(rows):
                        raise ValueError("Ảnh không còn trong phiên đang mở.")
                    _, staged = vision.commit_reply(self.window.session_catalog, a["run"], a["scene"], rows,
                                                    a["revisions"], a["mode"], digest, packet, reply, outcome)
                    if staged:
                        update_window(self.window, staged)
                    self.message = f"Đã lưu · {STATES[outcome]}"
                except (ValueError, sqlite3.Error) as exc:
                    self.message = str(exc)
        self.changed.emit()
        self.start_next()


def runner(window):
    if not hasattr(window, "_vision_review_runner"):
        window._vision_review_runner = ReviewRunner(window)
    return window._vision_review_runner


def start_auto_review_if_enabled(window):
    if not window._active_catalog_run_id or getattr(window.settings, "workflow_version", 2) < 3:
        return
    try:
        mode, instructions = vision.options(window.session_catalog.connection)
        if mode == "AUTO":
            tasks = ((window._active_catalog_run_id, scene, pair, mode, instructions, [])
                     for scene, rows in scene_groups(window) for pair in vision.conflict_pairs(rows))
            runner(window).schedule(tasks)
    except sqlite3.Error as exc:
        window.status_label.setText(f"Chưa mở được hàng đợi AI · {exc}")


class VisionDialog(QDialog):
    def __init__(self, window):
        super().__init__(window)
        self.window = window
        self.run = window._active_catalog_run_id
        self.db = window.session_catalog.connection
        self.worker = runner(window)
        self.setWindowTitle("Duyệt cảnh và AI cục bộ")
        self.resize(800, 620)
        body = QVBoxLayout(self)
        options = QHBoxLayout()
        self.mode = QComboBox()
        for k, label in MODES.items():
            self.mode.addItem(label, k)
        mode, instructions = vision.options(self.db)
        self.mode.setCurrentIndex(self.mode.findData(mode))
        self.instructions = QLineEdit(instructions)
        self.instructions.setMaxLength(1200)
        self.instructions.setPlaceholderText("Chỉ dẫn studio, ví dụ ưu tiên mọi người nhìn máy")
        options.addWidget(self.mode)
        options.addWidget(self.instructions, 1)
        save = QPushButton("Lưu chế độ")
        save.clicked.connect(self.save_mode)
        options.addWidget(save)
        body.addLayout(options)
        self.summary = QLabel()
        self.summary.setWordWrap(True)
        body.addWidget(self.summary)
        self.queue = QListWidget()
        self.pairs = []
        for scene, rows in scene_groups(window):
            pairs = list(vision.conflict_pairs(rows))
            default = False
            if not pairs:
                pairs = [tuple(sorted((rows[0].asset.asset_id, rows[1].asset.asset_id)))]
                default = True
            for pair in pairs:
                self.pairs.append((scene, pair))
                label = "So theo yêu cầu" if default else "Cần duyệt"
                self.queue.addItem(label + " · " + " ↔ ".join(frame_label(window.model.find(k)) for k in pair))
        body.addWidget(self.queue, 1)
        strip = QHBoxLayout()
        self.previews = []
        for i in range(2):
            column = QVBoxLayout()
            thumb = QLabel()
            thumb.setAlignment(Qt.AlignmentFlag.AlignCenter)
            thumb.setMinimumHeight(85)
            self.previews.append(thumb)
            column.addWidget(thumb)
            toolbar = QHBoxLayout()
            for title, fn in (("Xem ảnh", lambda checked=False, idx=i: self.open_frame(idx)),
                              ("Giữ", lambda checked=False, idx=i: self.choose(idx, True)),
                              ("Bỏ", lambda checked=False, idx=i: self.choose(idx, False))):
                b = QPushButton(title)
                b.clicked.connect(fn)
                toolbar.addWidget(b)
            column.addLayout(toolbar)
            strip.addLayout(column)
        body.addLayout(strip)
        from PySide6.QtWidgets import QPlainTextEdit
        self.evidence = QPlainTextEdit()
        self.evidence.setReadOnly(True)
        body.addWidget(self.evidence, 1)
        buttons = QHBoxLayout()
        for title, fn in (("So bằng AI cục bộ", self.ask), ("Phóng crop AI yêu cầu", self.ask_detail),
                          ("Dừng hàng đợi", self.worker.stop), ("Hoàn tác kết quả AI", self.undo),
                          ("Hoàn tác Giữ/Bỏ", self.undo_manual)):
            b = QPushButton(title)
            b.clicked.connect(fn)
            buttons.addWidget(b)
        body.addLayout(buttons)
        self.status = QLabel()
        self.status.setWordWrap(True)
        body.addWidget(self.status)
        close = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        close.rejected.connect(self.reject)
        body.addWidget(close)
        self.queue.currentRowChanged.connect(self.refresh)
        self.worker.changed.connect(self.refresh)
        self.mode.currentIndexChanged.connect(self.mode_label)
        self.mode_label()
        self.queue.setCurrentRow(0)
        self.refresh()

    def mode_label(self):
        self.summary.setText("Auto review dùng hạng và bộ trùng đã xác nhận. Lưu chế độ để tự hỏi "
                             "Ollama trên máy cho các cặp còn xung đột sau khi chốt phiên."
                             if self.mode.currentData() == "AUTO" else
                             "Trợ lý hiển thị cặp ảnh, dữ kiện và lời giải thích. Bấm so để gọi Ollama trên máy.")

    def save_mode(self):
        try:
            vision.save_options(self.db, self.mode.currentData(), self.instructions.text())
            if self.mode.currentData() == "AUTO":
                start_auto_review_if_enabled(self.window)
            else:
                self.worker.stop()
            self.status.setText("Đã lưu chế độ " + self.mode.currentText() + ".")
        except (ValueError, sqlite3.Error) as exc:
            self.status.setText(str(exc))

    def selected(self):
        i = self.queue.currentRow()
        return self.pairs[i] if 0 <= i < len(self.pairs) else (None, ())

    def refresh(self):
        scene, pair = self.selected()
        self.status.setText(self.worker.message)
        if not pair:
            self.evidence.setPlainText("Chưa có cảnh gồm ít nhất hai ảnh.")
            return
        labels = {k: self.window.model.find(k).asset.relative_path for k in pair}
        facts = []
        for j, k in enumerate(pair):
            r = self.window.model.find(k)
            thumb = QPixmap()
            if r.thumbnail_png and thumb.loadFromData(r.thumbnail_png):
                self.previews[j].setPixmap(thumb.scaled(240, 100, Qt.AspectRatioMode.KeepAspectRatio,
                                                        Qt.TransformationMode.SmoothTransformation))
            else:
                self.previews[j].setText(labels[k])
            rel = r.quality_evidence.get("burst_v3", {})
            lock = " · khóa tay" if r.decision.override is not None else ""
            rank = f" · hạng {r.decision.machine_rank}" if r.decision.machine_rank else ""
            facts.append(f"{labels[k]} · {decision_label(r)}{lock}{rank} · {rel.get('reason','')}")
        event = vision.last_result(self.db, self.run, pair)
        if event:
            answer = json.loads(event["reply"])
            facts.extend(("", "AI · "+ACTIONS[answer["action"]]+" · "+STATES[event["outcome"]]))
            info = json.loads(event["context"])
            if info.get("conflict"):
                facts.append(info["conflict"])
            if info.get("error"):
                facts.append("Chưa phân tích được · " + info["error"])
            for obs in answer["evidence"]:
                facts.append(f"{labels[obs['frame']]} · {obs['person'] or ''} {obs['region']} · {obs['observation']}")
            if answer["intent_hypothesis"]:
                facts.append("Giả thuyết ý đồ · "+answer["intent_hypothesis"])
            for crop in answer["needs_crop"]:
                facts.append(f"Cần phóng · {labels[crop['frame']]} · {crop['region']}")
        self.evidence.setPlainText("\n".join(facts))

    def ask_detail(self):
        _, pair = self.selected()
        event = vision.last_result(self.db, self.run, pair)
        crops = json.loads(event["reply"])["needs_crop"] if event else []
        if crops:
            self.submit(crops)
        else:
            self.status.setText("Chưa có yêu cầu crop cho cặp này.")

    def ask(self):
        self.submit([])

    def submit(self, crops):
        scene, pair = self.selected()
        if pair:
            self.worker.schedule([(self.run, scene, pair, self.mode.currentData(), self.instructions.text(), crops)])

    def open_frame(self, i):
        _, pair = self.selected()
        if pair:
            self.window.open_photo(pair[i])
            self.refresh()

    def choose(self, i, keep):
        _, pair = self.selected()
        if pair:
            self.window.set_manual_choice(pair[i], keep)
            self.refresh()

    def undo_manual(self):
        self.window.undo_review()
        self.refresh()

    def undo(self):
        _, pair = self.selected()
        event = vision.last_result(self.db, self.run, pair)
        if event:
            try:
                rows = [self.window.model.find(k) for k in pair]
                changed = vision.undo_reply(self.window.session_catalog, self.run, event["id"], rows)
                if changed:
                    update_window(self.window, changed)
                self.refresh()
            except (ValueError, sqlite3.Error) as exc:
                self.status.setText(str(exc))


def open_vision_review(window):
    if not window.analysis_finished or not window._active_catalog_run_id:
        window.status_label.setText("Chốt phiên để mở hàng đợi duyệt cảnh.")
        return
    dialog = VisionDialog(window)
    try:
        dialog.exec()
    finally:
        dialog.deleteLater()
