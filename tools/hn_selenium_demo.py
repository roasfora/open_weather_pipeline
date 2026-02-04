from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from bs4 import BeautifulSoup

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


# ----------------------------
# Config
# ----------------------------
URL = "https://news.ycombinator.com/"
PAGES_TO_SCRAPE = 2  # 1 ou 2 (para aula, 2 é ótimo: mostra o clique no "More")

ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")

raw_dir = Path("data/bronze/hn/raw_html")
tab_dir = Path("data/bronze/hn/tabular")
raw_dir.mkdir(parents=True, exist_ok=True)
tab_dir.mkdir(parents=True, exist_ok=True)


# ----------------------------
# Selenium: abre browser e navega
# ----------------------------
options = Options()
# Dica didática: comente o headless para o aluno "ver" o browser clicando
# options.add_argument("--headless=new")
options.add_argument("--window-size=1400,900")

driver = webdriver.Chrome(
    service=Service(ChromeDriverManager().install()),
    options=options
)
wait = WebDriverWait(driver, 15)

driver.get(URL)

rows = []

for page in range(1, PAGES_TO_SCRAPE + 1):
    # espera os títulos carregarem (garante que a página está pronta)
    wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, "span.titleline a")))

    # pega o HTML "final" (depois do browser renderizar)
    html = driver.page_source

    # salva raw HTML de cada página (legal para mostrar)
    raw_path = raw_dir / f"hn_page{page}_{ts}.html"
    raw_path.write_text(html, encoding="utf-8")

    # parseia o HTML com BeautifulSoup (Selenium + BS é comum)
    soup = BeautifulSoup(html, "lxml")

    for a in soup.select("span.titleline a"):
        rows.append({
            "page": page,
            "title": a.get_text(strip=True),
            "url": a.get("href"),
            "scraped_at_utc": ts
        })

    # vai para a próxima página clicando no "More"
    if page < PAGES_TO_SCRAPE:
        wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "a.morelink"))).click()

driver.quit()

df = pd.DataFrame(rows).drop_duplicates(subset=["url"])

csv_path = tab_dir / f"hn_selenium_{ts}.csv"
df.to_csv(csv_path, index=False, encoding="utf-8")

print("✅ Selenium demo finalizado")
print("CSV:", csv_path)
print("Linhas:", len(df))
print(df.head(10))
