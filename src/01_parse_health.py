"""
01_parse_health.py
Stream the Apple Health export (export.zip, ~800 MB of XML) and pull out only
the records this project needs, as tidy CSVs.

Usage:
    python3 01_parse_health.py /path/to/export.zip ../data

Why streaming: export.xml is too big to load into memory at once, so this uses
ElementTree.iterparse and clears each element after reading it.
"""
import csv
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

KEEP = {
    "HKQuantityTypeIdentifierStepCount": "steps",
    "HKQuantityTypeIdentifierWalkingSpeed": "walking_speed_mph",
    "HKQuantityTypeIdentifierWalkingStepLength": "step_length_in",
    "HKQuantityTypeIdentifierWalkingDoubleSupportPercentage": "double_support_pct",
    "HKQuantityTypeIdentifierHeartRate": "heart_rate_bpm",
    "HKQuantityTypeIdentifierDistanceWalkingRunning": "distance_mi",
}


def main(zip_path: str, out_dir: str) -> None:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    counts = {}
    with zipfile.ZipFile(zip_path) as z, open(out / "health_records.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["metric", "source", "start", "end", "value", "unit"])
        with z.open("apple_health_export/export.xml") as xml:
            for _, el in ET.iterparse(xml, events=("end",)):
                if el.tag == "Record":
                    metric = KEEP.get(el.get("type"))
                    if metric:
                        w.writerow([metric, el.get("sourceName"), el.get("startDate"),
                                    el.get("endDate"), el.get("value"), el.get("unit")])
                        counts[metric] = counts.get(metric, 0) + 1
                el.clear()  # keep memory flat
    for k, v in sorted(counts.items()):
        print(f"{k:22s} {v:>9,d} records")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
