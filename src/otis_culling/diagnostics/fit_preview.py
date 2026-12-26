"""Bounded, path-free timing receipts for profile previews."""
from datetime import datetime, timezone
import json
from pathlib import Path
from time import perf_counter
from uuid import uuid4


def phase_times(metrics, rows):
    for row in rows or ():
        q = row.quality_evidence
        if "delivery_summary_v9" in q:
            delivery = q["delivery_summary_v9"]
            if delivery.get("selector_version") == 4:
                metrics["v10_ms"] = delivery.get("elapsed_ms")
        if "keep_budget_summary_v6" in q:
            budget = q["keep_budget_summary_v6"]
            metrics.update(budget_ms=budget.get("elapsed_ms"), fit_ms=budget.get("fit_ms"),
                           dino_ms=budget.get("subject_ms"), grouping_hit=bool(budget.get("preview_reused")))


class PreviewLog:
    def __init__(self, root, count):
        self.path = Path(root) / "diagnostics"
        self.token = uuid4().hex
        self.count = count
        self.start("preview")

    def start(self, event):
        self.started = perf_counter()
        self.data = dict(event=event, click=self.token, assets=self.count, hit=False,
                         reason="validation" if event == "preview" else "full_verification")

    def write(self, outcome):
        self.data.update(outcome=outcome, utc=datetime.now(timezone.utc).isoformat(),
                         total_ms=round((perf_counter() - self.started) * 1000, 2))
        try:
            self.path.mkdir(exist_ok=True, parents=True)
            dest = self.path / ("fit-preview-" + self.data["utc"][:10] + ".jsonl")
            with dest.open("a", encoding="utf8") as stream:
                stream.write(json.dumps(self.data) + "\n")
        except OSError:
            pass
