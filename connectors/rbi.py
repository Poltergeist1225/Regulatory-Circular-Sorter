import json
import requests
from bs4 import BeautifulSoup
from datetime import datetime

RBI_URL = "https://www.rbi.org.in/Scripts/NotificationUser.aspx"
PDF_PREFIX = "rbidocs.rbi.org.in/rdocs/notification/PDFs/"
JSON_PATH = "rbi_circulars.json"


class RBIConnector:
    def __init__(self):
        self.latest_saved_date = self._load_latest_saved_date()

    # ---------------------------------------------------------
    # STEP 1: Read latest date from existing JSON
    # ---------------------------------------------------------
    def _load_latest_saved_date(self):
        try:
            with open(JSON_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
        except FileNotFoundError:
            return None

        latest = data.get("latest_circular_date")
        if not latest:
            return None

        try:
            parsed = datetime.strptime(latest, "%d/%m/%Y")
            print(f"[RBI] Latest saved circular date: {latest}")
            return parsed
        except ValueError:
            return None

    # ---------------------------------------------------------
    # STEP 2: Scrape RBI base page and find newer circulars
    # ---------------------------------------------------------
    def fetch_new_circulars(self):
        print("[RBI] Fetching RBI notifications page")

        response = requests.get(
            RBI_URL,
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=15
        )
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        new_circulars = []
        current_date = None

        for row in soup.find_all("tr"):

            # -------- FIXED DATE ROW DETECTION --------
            date_cell = row.find("td", class_="tableheader")
            if date_cell:
                raw_date = date_cell.get_text(strip=True)
                try:
                    current_date = datetime.strptime(raw_date, "%b %d, %Y")
                    print(f"[RBI] Found date row: {raw_date}")
                except ValueError:
                    current_date = None
                continue
            # ------------------------------------------

            # -------- Notification row --------
            link_tag = row.find(
                "a",
                href=lambda h: h and PDF_PREFIX in h
            )
            if not link_tag or not current_date:
                continue

            # Compare with latest saved date
            if self.latest_saved_date and current_date <= self.latest_saved_date:
                continue

            cells = row.find_all("td")
            title = cells[0].get_text(strip=True) if cells else None


            circular = {
                "regulator": "RBI",
                "source": "notification",
                "pdf_url": link_tag["href"].strip(),
                "title": title,
                "published_date": current_date.strftime("%d/%m/%Y"),
                "discovered_at": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
            }

            new_circulars.append(circular)

        print(f"[RBI] New circulars found: {len(new_circulars)}")
        return new_circulars
