"""
download_samples.py
Downloads free medical PDFs into data/pdfs/ so you can test MedQuery AI immediately.
Run: python download_samples.py
"""

import os
import urllib.request
from pathlib import Path

SAVE_DIR = Path("data/pdfs")
SAVE_DIR.mkdir(parents=True, exist_ok=True)

SAMPLES = [
    {
        "name": "WHO_Diabetes_Factsheet.pdf",
        "url":  "https://www.who.int/docs/default-source/wpro---documents/health-topic/diabetes/2021-who-western-pacific-diabetes-factsheet.pdf",
        "desc": "WHO Diabetes Fact Sheet"
    },
    {
        "name": "NIH_High_Blood_Pressure.pdf",
        "url":  "https://www.nhlbi.nih.gov/files/docs/public/heart/hbp_low.pdf",
        "desc": "NIH High Blood Pressure Guide"
    },
    {
        "name": "CDC_Diabetes_Statistics.pdf",
        "url":  "https://www.cdc.gov/diabetes/pdfs/data/statistics/national-diabetes-statistics-report.pdf",
        "desc": "CDC National Diabetes Statistics Report"
    },
]

print("=" * 52)
print("  MedQuery AI — Sample PDF Downloader")
print("=" * 52)

headers = {"User-Agent": "Mozilla/5.0 (compatible; MedQueryAI/1.0)"}

downloaded = 0
for item in SAMPLES:
    save_path = SAVE_DIR / item["name"]
    print(f"\n→ {item['desc']}")
    print(f"  Saving to: {save_path}")

    if save_path.exists():
        print("  Already downloaded — skipping.")
        downloaded += 1
        continue

    try:
        req = urllib.request.Request(item["url"], headers=headers)
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = resp.read()
        if len(data) < 1000:
            raise ValueError("File too small — likely not a valid PDF")
        save_path.write_bytes(data)
        print(f"  ✓ Done ({len(data) // 1024} KB)")
        downloaded += 1
    except Exception as e:
        print(f"  ✗ Failed: {e}")

print(f"\n{'='*52}")
print(f"  {downloaded}/{len(SAMPLES)} files downloaded to data/pdfs/")
print("=" * 52)

if downloaded == 0:
    print("""
MANUAL OPTION:
Place any medical PDF in the data/pdfs/ folder, then
upload it through the web interface at http://127.0.0.1:8000

Free PDF sources:
  • https://www.who.int/publications
  • https://www.nhlbi.nih.gov/health-topics
  • https://www.cdc.gov/chronicdisease
""")
else:
    print("""
Next step:
  1. Start the server:   python main.py
  2. Open browser:       http://127.0.0.1:8000
  3. Upload the PDFs from data/pdfs/ via the sidebar
  4. Start asking questions!
""")
