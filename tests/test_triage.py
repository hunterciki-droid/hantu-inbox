"""Classifier tests — every fixture must get its expected verdict."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "app"))
from triage import triage  # noqa: E402

FIXTURES = Path(__file__).resolve().parent.parent / "fixtures"


def main() -> int:
    failed = 0
    for path in sorted(FIXTURES.glob("*.json")):
        fx = json.loads(path.read_text())
        got = triage(fx["from"], fx["subject"], fx["body"])
        ok = got["verdict"] == fx["expected"]
        mark = "PASS" if ok else "FAIL"
        if not ok:
            failed += 1
        print(f"{mark} {path.name}: expected {fx['expected']}, "
              f"got {got['verdict']} (rule={got['rule']}, "
              f"program={got['program']}, amount={got['amount']}, "
              f"ticket={got['ticket']})")
    print(f"\n{len(list(FIXTURES.glob('*.json'))) - failed}/"
          f"{len(list(FIXTURES.glob('*.json')))} fixtures passed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
