#!/usr/bin/env python3
"""Fetch recent water-transport related news for the EIS portal ticker.

Sources (in order of preference):
1. mininfra.gov.ua homepage news cards (/news/...)
2. cfts.org.ua water-related articles
3. Curated recent articles (fallback)

Writes news.json in the repository root.
"""

from __future__ import annotations

import datetime
import json
import re
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "uk-UA,uk;q=0.9,en;q=0.8",
}

LIMIT = 5
WINDOW_DAYS = 14

WATER_KEYWORDS = (
    "водн", "порт", "морськ", "дунай", "судно", "флот", "ампу",
    "мореплав", "гавань", "причал", "барж", "річк", "ізмаїл",
    "рені", "чорноморськ", "одеськ", "південн", "пароплав",
    "понтон", "нібулон", "буксир", "лайнер", "танкер", "балкер",
)

# Prefer Ukraine-related water news
UA_HINTS = (
    "україн", "украин", "одес", "ізмаїл", "рені", "дунай", "ампу",
    "нібулон", "чорномор", "південн", "київ", "дніпр", "миколаїв",
    "херсон", "маріупол", "бердян", "усть-дунай",
)

UA_MONTHS = {
    "січня": 1, "лютого": 2, "березня": 3, "квітня": 4,
    "травня": 5, "червня": 6, "липня": 7, "серпня": 8,
    "вересня": 9, "жовтня": 10, "листопада": 11, "грудня": 12,
}

CURATED_FALLBACK = [
    {
        "title": "Управління морським та внутрішнім водним транспортом у 2025 році: ключові результати та плани на 2026 рік",
        "url": "https://mindev.gov.ua/news/upravlinnia-morskym-ta-vnutrishnim-vodnym-transportom-u-2025-rotsi-kliuchovi-rezultaty-ta-plany-na-2026-rik",
        "published_at": "2025-12-23T00:00:00+00:00",
    },
    {
        "title": "«Шляхи солідарності»: Україна і Єврокомісія працюють над покращенням умов судноплавства на Дунаї",
        "url": "https://www.ukrinform.ua/rubric-economy/4194374-slahi-solidarnosti-ukraina-i-evrokomisia-pracuut-nad-pokrasennam-umov-sudnoplavstva-na-dunai.html",
        "published_at": "2026-12-11T18:59:00+00:00",
    },
    {
        "title": "Ключовим напрямом експорту та імпорту в Україні залишається морська логістика — Мінрозвитку",
        "url": "https://cfts.org.ua/news/2026/01/05/klyuchovim_napryamom_eksportu_ta_importu_v_ukrani_zalishaetsya_vodna_logistika_minrozvitku_85447",
        "published_at": "2026-01-05T00:00:00+00:00",
    },
]


def parse_date(text: str):
    if not text:
        return None
    text = " ".join(str(text).split())

    m1 = re.search(r"\b(\d{2})\.(\d{2})\.(\d{4})\b", text)
    if m1:
        d, m, y = map(int, m1.groups())
        try:
            return datetime.datetime(y, m, d, tzinfo=datetime.timezone.utc)
        except ValueError:
            return None

    m2 = re.search(r"\b(\d{4})-(\d{2})-(\d{2})\b", text)
    if m2:
        y, m, d = map(int, m2.groups())
        try:
            return datetime.datetime(y, m, d, tzinfo=datetime.timezone.utc)
        except ValueError:
            return None

    m3 = re.search(r"(\d{1,2})\s+([А-Яа-яІіЇїЄєҐґ]+)\s+(\d{4})", text)
    if m3:
        d = int(m3.group(1))
        mon = UA_MONTHS.get(m3.group(2).lower())
        y = int(m3.group(3))
        if mon:
            try:
                return datetime.datetime(y, mon, d, tzinfo=datetime.timezone.utc)
            except ValueError:
                return None
    return None


def is_water_related(title: str) -> bool:
    low = title.lower()
    # Avoid false positives like "транспорт" matching "порт"
    for k in WATER_KEYWORDS:
        if len(k) <= 4:
            if re.search(r'(?<![а-яіїєґa-z])' + re.escape(k), low):
                return True
        elif k in low:
            return True
    return False


def ua_score(title: str) -> int:
    low = title.lower()
    return sum(1 for k in UA_HINTS if k in low)


def find_nearby_date(node):
    current = node
    for _ in range(6):
        if current is None:
            break
        time_tag = current.find("time") if hasattr(current, "find") else None
        if time_tag:
            dt = parse_date(time_tag.get("datetime") or time_tag.get_text(" ", strip=True))
            if dt:
                return dt
        dt = parse_date(current.get_text(" ", strip=True) if hasattr(current, "get_text") else "")
        if dt:
            return dt
        current = getattr(current, "parent", None)
    return None


def scrape_mininfra_home():
    url = "https://mininfra.gov.ua/"
    try:
        resp = requests.get(url, headers=HEADERS, timeout=25)
        resp.raise_for_status()
    except Exception as exc:
        print(f"[warn] mininfra home failed: {exc}")
        return []

    soup = BeautifulSoup(resp.text, "html.parser")
    items = []
    seen = set()

    for link in soup.select('a[href*="/news/"]'):
        title = " ".join(link.get_text(" ", strip=True).split())
        href = (link.get("href") or "").strip()
        if not href or len(title) < 20:
            continue
        if title.lower().startswith("читати новину"):
            continue

        full_url = urljoin(url, href)
        if full_url in seen:
            continue
        seen.add(full_url)

        dt = find_nearby_date(link)
        items.append({
            "title": title,
            "url": full_url,
            "published_at": dt.isoformat() if dt else None,
            "_water": is_water_related(title),
        })
    return items


def scrape_mininfra_news_list():
    urls = [
        "https://mininfra.gov.ua/timeline?type=posts&category_id=2",
        "https://mininfra.gov.ua/news",
    ]
    items = []
    seen = set()

    for url in urls:
        try:
            resp = requests.get(url, headers=HEADERS, timeout=25)
            resp.raise_for_status()
        except Exception as exc:
            print(f"[warn] list {url} failed: {exc}")
            continue

        soup = BeautifulSoup(resp.text, "html.parser")
        for link in soup.select("a[href]"):
            title = " ".join(link.get_text(" ", strip=True).split())
            href = (link.get("href") or "").strip()
            if not href or len(title) < 25:
                continue
            if "/news/" not in href:
                continue
            if title.lower().startswith("читати новину"):
                continue

            full_url = urljoin(url, href)
            if full_url in seen:
                continue
            seen.add(full_url)

            dt = find_nearby_date(link)
            items.append({
                "title": title,
                "url": full_url,
                "published_at": dt.isoformat() if dt else None,
                "_water": is_water_related(title),
            })
    return items


def scrape_cfts():
    url = "https://cfts.org.ua/news"
    try:
        resp = requests.get(url, headers=HEADERS, timeout=20)
        resp.raise_for_status()
    except Exception as exc:
        print(f"[warn] cfts failed: {exc}")
        return []

    soup = BeautifulSoup(resp.text, "html.parser")
    items = []
    seen = set()

    for link in soup.select('a[href*="/news/"]'):
        href = (link.get("href") or "").strip()
        if not href:
            continue
        # Prefer short title from span/h* child
        title_el = link.find(["span", "h2", "h3", "h4"])
        title = " ".join((title_el or link).get_text(" ", strip=True).split())
        # Strip trailing date fragments
        title = re.sub(r"\s*\d{1,2}\s+[а-яіїєґ]+\s+\d{4}.*$", "", title, flags=re.I).strip()
        title = re.sub(r"\s*\d{1,2}\s+[а-яіїєґ]+\s+\d{4},\s*\d{1,2}:\d{2}.*$", "", title, flags=re.I).strip()
        if len(title) < 25 or len(title) > 180:
            continue
        full_url = urljoin(url, href)
        if full_url in seen:
            continue
        seen.add(full_url)

        if not is_water_related(title):
            continue

        dt = find_nearby_date(link)
        items.append({
            "title": title,
            "url": full_url,
            "published_at": dt.isoformat() if dt else None,
            "_water": True,
            "_ua": ua_score(title),
        })
    return items


def _parse_iso(s: str):
    return datetime.datetime.fromisoformat(s.replace("Z", "+00:00"))


def pick_items(candidates, now):
    cutoff = now - datetime.timedelta(days=WINDOW_DAYS)

    def sort_key(it):
        ts = it.get("published_at")
        try:
            return _parse_iso(ts) if ts else datetime.datetime.min.replace(tzinfo=datetime.timezone.utc)
        except Exception:
            return datetime.datetime.min.replace(tzinfo=datetime.timezone.utc)

    water = [c for c in candidates if c.get("_water")]
    recent_water = []
    for c in water:
        ts = c.get("published_at")
        if not ts:
            recent_water.append(c)
            continue
        try:
            if _parse_iso(ts) >= cutoff:
                recent_water.append(c)
        except Exception:
            recent_water.append(c)

    pool = recent_water or water or candidates

    def rank(it):
        # higher is better: UA score first, then recency
        return (it.get("_ua") or ua_score(it.get("title", "")), sort_key(it))

    seen = set()
    unique = []
    for it in sorted(pool, key=rank, reverse=True):
        u = it["url"]
        if u in seen:
            continue
        seen.add(u)
        unique.append({
            "title": it["title"],
            "url": it["url"],
            "published_at": it.get("published_at"),
        })
        if len(unique) >= LIMIT:
            break
    return unique


def main():
    now = datetime.datetime.now(datetime.timezone.utc)
    candidates = []

    for scraper in (scrape_mininfra_home, scrape_mininfra_news_list, scrape_cfts):
        try:
            candidates.extend(scraper())
        except Exception as exc:
            print(f"[warn] scraper error: {exc}")

    result = pick_items(candidates, now)

    if not result:
        print("[info] using curated fallback news")
        result = CURATED_FALLBACK[:LIMIT]

    payload = {
        "updated_at": now.isoformat(),
        "window_days": WINDOW_DAYS,
        "count": len(result),
        "items": result,
    }

    with open("news.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    print(f"[ok] wrote news.json with {len(result)} items")
    for it in result:
        print(" -", it["title"][:90])


if __name__ == "__main__":
    main()
