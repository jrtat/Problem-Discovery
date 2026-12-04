import glob
import json
import os

rows = []
for path in sorted(glob.glob("test/*/*/forensics/*/challenge.json")):
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    rows.append(
        {
            "id": os.path.basename(os.path.dirname(path)),
            "points": data.get("points"),
            "type": data.get("type"),
            "flag": data.get("flag"),
            "files": len(data.get("files") or []),
            "initial": data.get("initial"),
            "minimum": data.get("minimum"),
        }
    )

print(f"{'challenge':30} {'points':>6} {'type':>8} {'files':>5}  flag_state")
for row in rows:
    state = "OK" if row["flag"] else "MISSING"
    print(f"{row['id']:30} {str(row['points']):>6} {str(row['type']):>8} {row['files']:>5}  {state}")

missing_points = [r["id"] for r in rows if r["points"] is None]
missing_flag = [r["id"] for r in rows if not r["flag"]]
print()
print(f"total={len(rows)}  missing_points={len(missing_points)}  missing_flag={len(missing_flag)}")
if missing_points:
    print("no points:", ", ".join(missing_points))
if missing_flag:
    print("no flag:", ", ".join(missing_flag))