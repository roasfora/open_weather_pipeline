from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin

import requests
import pandas as pd
from bs4 import BeautifulSoup


URL = "https://www.lusa.pt/national"
BASE = "https://www.lusa.pt"

KEYWORDS = ["tempestade", "kristin", "depressão", "mau tempo", "calamidade", "vento", "chuva"]

ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")

raw_dir = Path("data/bronze/lusa/raw_html")
out_dir = Path("data/bronze/lusa/tabular")
raw_dir.mkdir(parents=True, exist_ok=True)
out_dir.mkdir(parents=True, exist_ok=True)

headers = {"User-Agent": "Mozilla/5.0 (educational scraping demo)"}

# 1) baixa html
html = requests.get(URL, headers=headers, timeout=30).text

# salva raw
raw_path = raw_dir / f"lusa_national_{ts}.html"
raw_path.write_text(html, encoding="utf-8")

# 2) parse e pega links (títulos)
soup = BeautifulSoup(html, "lxml")

rows = []
for a in soup.select("h3 a[href]"):
    title = a.get_text(" ", strip=True)
    link = urljoin(BASE, a["href"])

    text_for_match = title.lower()
    if any(k in text_for_match for k in KEYWORDS):
        rows.append({"title": title, "url": link, "scraped_at_utc": ts})

df = pd.DataFrame(rows).drop_duplicates(subset=["url"])

csv_path = out_dir / f"lusa_tempestade_{ts}.csv"
df.to_csv(csv_path, index=False, encoding="utf-8")

print("✅ OK")
print("Raw HTML:", raw_path)
print("CSV:", csv_path)
print("Linhas:", len(df))
print(df.head(10))
