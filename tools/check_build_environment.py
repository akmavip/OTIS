"""Report and validate the locked Windows build environment."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import sys
from dependency_environment import inspect_environment

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--lock", type=Path, default=Path("requirements-windows-build.txt"))
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    report = inspect_environment(args.lock)
    print(json.dumps(report, ensure_ascii=False, indent=2) if args.json else
          f"machine={report['machine']} python={report['python']} missing={len(report['missing'])} "
          f"mismatched={len(report['mismatched'])} ok={report['ok']}")
    if report["missing"]:
        print("Missing packages: " + ", ".join(report["missing"]))
    if report["mismatched"]:
        print("Mismatched packages: " + ", ".join(item["package"] for item in report["mismatched"]))
    if report["cv2"]:
        print("cv2 check: " + json.dumps(report["cv2"], ensure_ascii=False))
    return 0 if report["ok"] else 1

if __name__ == "__main__":
    sys.exit(main())
