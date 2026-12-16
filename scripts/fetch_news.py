import json
import re
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup

URL = "https://mininfra.gov.ua/timeline?&type=posts&category_id=2&tag=vodniy-transport"
BASE_URL = "https://mininfra.gov.ua"
OUTPUT_FILE = "news.json"

def fetch_latest_news():
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    
    response = requests.get(URL, headers=headers, timeout=15)
    response.raise_for_status()
    
    soup = BeautifulSoup(response.text, "html.parser")
    news_list = []
    
    # Шукаємо посилання на новини (на сайті mininfra.gov.ua вони зазвичай ведуть на /news/...)
    seen_urls = set()
    
    for a_tag in soup.find_all("a", href=True):
        href = a_tag["href"]
        
        # Фільтруємо лише посилання на конкретні новини
        if "/news/" in href and not href.endswith("/news/"):
            full_url = urljoin(BASE_URL, href)
            
            if full_url in seen_urls:
                continue
                
            title = a_tag.get_text(strip=True)
            # Ігноруємо порожні посилання або занадто короткі (наприклад, кнопки "Детальніше")
            if not title or len(title) < 15:
                continue
                
            seen_urls.add(full_url)
            
            # Намагаємося знайти дату та картинку в батьківському блоці картки новини
            parent = a_tag.find_parent(["div", "article", "li"])
            date_text = ""
            image_url = ""
            
            if parent:
                # Пошук дати (формат ДД.ММ.РРРР або текстовий)
                parent_text = parent.get_text(" ", strip=True)
                date_match = re.search(r"\b\d{2}\.\d{2}\.\d{4}\b", parent_text)
                if date_match:
                    date_text = date_match.group(0)
                
                # Пошук зображення
                img_tag = parent.find("img")
                if img_tag and img_tag.get("src"):
                    image_url = urljoin(BASE_URL, img_tag["src"])
            
            news_list.append({
                "title": title,
                "url": full_url,
                "date": date_text,
                "image": image_url
            })
            
            if len(news_list) == 3:
                break

    if not news_list:
        raise ValueError("Не вдалося знайти жодної новини. Можливо, змінилася структура сайту.")

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(news_list, f, ensure_ascii=False, indent=2)
        
    print(f"Успішно збережено {len(news_list)} новин у {OUTPUT_FILE}")

if __name__ == "__main__":
    fetch_latest_news()
