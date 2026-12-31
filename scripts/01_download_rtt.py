"""Download and unzip the monthly NHS England RTT Full CSV files.

Usage: python 01_download_rtt.py rtt_links.csv rtt_data
Existing files are skipped, so the script can be re-run after an interruption.
"""
import csv
import shutil
import sys
import time
import urllib.request
import zipfile
from pathlib import Path

links_file, out_dir = sys.argv[1], Path(sys.argv[2])
zip_dir = out_dir / "zips"
csv_dir = out_dir / "csv"
zip_dir.mkdir(parents=True, exist_ok=True)
csv_dir.mkdir(parents=True, exist_ok=True)

with open(links_file, newline="") as f:
    links = list(csv.DictReader(f))

failed = []
for row in links:
    month, url = row["month"], row["url"]
    target = zip_dir / f"{month}.zip"
    if not target.exists():
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=120) as r, open(target, "wb") as w:
                w.write(r.read())
            time.sleep(1)
        except Exception as e:
            failed.append(month)
            print(f"{month} FAILED: {e}")
            continue
    if not list(csv_dir.glob(f"{month}__*.csv")):
        with zipfile.ZipFile(target) as z:
            for name in z.namelist():
                if name.lower().endswith(".csv"):
                    z.extract(name, csv_dir / "_tmp")
                    (csv_dir / "_tmp" / name).rename(csv_dir / f"{month}__{Path(name).name}")
    print(f"{month} ok")

shutil.rmtree(csv_dir / "_tmp", ignore_errors=True)
print(f"done: {len(links) - len(failed)}/{len(links)} months, failed: {failed}")
