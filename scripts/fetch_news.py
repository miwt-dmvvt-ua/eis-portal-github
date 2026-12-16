import datetime
import json
import re
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup

URL = "https://mininfra.gov.ua/timeline?type=posts&category_id=2&tag=vodniy-transport"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    )
}
LIMIT = 3
WINDOW_DAYS = 3


def parse_date(text: str):
    text = text.strip()
    m1 = re.search(r"\b(\d{2})\.(\d{2})\.(\d{4})\b", text)
    if m1:
        d, m, y = map(int, m1.groups())
        return datetime.datetime(y, m, d, tzinfo=datetime.timezone.utc)
    m2 = re.search(r"\b(\d{4})-(\d{2})-(\d{2})\b", text)
    if m2:
        y, m, d = map(int, m2.groups())
        return datetime.datetime(y, m, d, tzinfo=datetime.timezone.utc)
    return None


def find_card_date(link):
    # Шукаємо дату в найближчих батьківських елементах картки
    current = link
    for _ in range(4):
        current = current.parent
        if not current:
            break
        time_tag = current.find("time")
        if time_tag:
            dt = parse_date(time_tag.get("datetime", "") or time_tag.get_text(" ", strip=True))
            if dt:
                return dt
        dt = parse_date(current.get_text(" ", strip=True))
        if dt:
            return dt
    return None


def main():
    resp = requests.get(URL, headers=HEADERS, timeout=25)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    now = datetime.datetime.now(datetime.timezone.utc)
    cutoff = now - datetime.timedelta(days=WINDOW_DAYS)

    recent_items = []
    fallback_items = []
    seen_urls = set()
    seen_titles = set()

    for link in soup.select("a[href]"):
        title = " ".join(link.get_text(" ", strip=True).split())
        href = link.get("href", "").strip()
        if not href or len(title) < 15:
            continue
        if "/news/" not in href and "/posts/" not in href:
            continue

        full_url = urljoin(URL, href)
        if full_url in seen_urls or title in seen_titles:
            continue

        seen_urls.add(full_url)
        seen_titles.add(title)

        dt = find_card_date(link)
        item = {
            "title": title,
            "url": full_url,
            "published_at": dt.isoformat() if dt else None,
        }

        fallback_items.append(item)
        if dt and dt >= cutoff:
            recent_items.append(item)

        if len(recent_items) >= LIMIT and len(fallback_items) >= LIMIT:
            break

    result = recent_items[:LIMIT] if recent_items else fallback_items[:LIMIT]

    payload = {
        "updated_at": now.isoformat(),
        "window_days": WINDOW_DAYS,
        "count": len(result),
        "items": result,
    }

    with open("news.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
