import csv
import json
import sys
from collections import defaultdict, Counter
from pathlib import Path
from zipfile import ZipFile

root = Path(sys.argv[1])
with ZipFile(root / "Trust_Classification_json.zip") as archive:
    member, = [s for s in archive.namelist() if s.endswith(".json") and not s.startswith("__MACOSX")]
    released = {r["id"]: r["LLM_Predictions"] for r in json.load(archive.open(member))}
with (root / "AnnotatedData_Trust_2026.csv").open(encoding="utf-8-sig", newline="") as stream:
    rows = list(csv.DictReader(stream))
for minimum in (0, 3):
    by_id = defaultdict(set)
    for r in rows:
        if int(r["agreement_level"].split("/")[0]) >= minimum:
            by_id[r["id"]].add(r["majority_Label"].strip())
    totals = Counter()
    for key, labels in by_id.items():
        if key not in released:
            continue
        totals["matched"] += 1
        if len(labels) != 1:
            totals["conflict"] += 1
            continue
        label, = labels
        if label not in {"Trust","Distrust","Both","Neither"}:
            totals["tied"] += 1
            continue
        totals["single"] += 1
        totals["agree"] += label == released[key]
        if label != "Neither":
            totals["non_neither"] += 1
            totals["excluded"] += released[key] == "Neither"
    print(minimum, len(rows), len(by_id), dict(totals))
