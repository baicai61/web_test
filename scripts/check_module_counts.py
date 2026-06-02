"""检查各模块配额与实际题量是否一致。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.modules.practice.catalog import MODULE_QUOTAS
from app.modules.practice.data import QUESTIONS

counts = {}
for q in QUESTIONS:
    key = (q["category"], q["module"])
    counts[key] = counts.get(key, 0) + 1

mismatches = []
for key, target in MODULE_QUOTAS.items():
    actual = counts.get(key, 0)
    status = "OK" if actual == target else "MISMATCH"
    print(f"{key[1]}: target={target} actual={actual} {status}")
    if actual != target:
        mismatches.append({"module": key[1], "target": target, "actual": actual})

print(f"\nTotal questions: {len(QUESTIONS)}")
if mismatches:
    print(f"MISMATCHES: {len(mismatches)}")
    sys.exit(1)
