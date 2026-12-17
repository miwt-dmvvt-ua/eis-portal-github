# ⚓ Єдина Інформаційна Система ДМВВТ (ЄІС)

Портал консолідації реєстрів, цифрових проєктів, секторальних модулів моніторингу та інструментів розробника Департаменту морського та внутрішнього водного транспорту України.

**Сайт:** https://miwt-dmvvt-ua.github.io/eis-portal-github/

## Основні можливості та інтерфейс

* **Адаптивний макет на всю робочу зону:** ширина контейнера `max-w-[1600px]`, плавна перебудова сітки карток під будь-яку діагональ екрана:
  * `< 640px` — 1 колонка;
  * `640px–1179px` — 2 колонки;
  * `1180px–1439px` — 3 колонки;
  * `≥ 1440px` — **4 плитки у ряд**.
* **Оновлений банер (шапка):**
  * Емблема з `./assets/icons.js` (клас `.ps-brand-mark.no-halo`, без кольорового ореолу/обтікання).
  * Згруповані брендові елементи ліворуч та елементи керування праворуч.
  * **Живий годинник Київського часу (`Europe/Kyiv`)** у форматі `ГГ:ХХ` із днем тижня та датою (наприклад, `Чт, 17.12`).
  * Пошук у реальному часі за назвою, описом, підрозділом, URL і тегами.
  * Керування масштабом шрифту (`A-` / `A` / `A+`) зі збереженням у `localStorage`.
* **Режими перегляду:** `Плитки`, `Список`, `Компакт` + фільтрація за типом ресурсу (`siteType`).
* **Новинна стрічка (`НОВИНИ ГАЛУЗІ`):** автоматичне підвантаження `news.json`, пауза при наведенні, ручне оновлення.
* **Секторальні модулі (вмикаються в адмін-панелі):** AIS-дислокація суден, гідрометеомоніторинг портів (`Open-Meteo`), графік активності (`Chart.js`) та журнал переходів.

## Адмін-режим

* Пароль: будь-яке ціле число **від 2101 до 2110** включно.
* Зміни карток зберігаються в `localStorage` браузера.
* На плитках доступні швидкі дії: `▲` / `▼` (порядок), `👁️` (видимість), `✏️` (редагування), `🗑️` (видалення).

### Автопублікація `projects_config.json` (`repository_dispatch`)

Безпечніший шлях, ніж прямий запис через Contents API:

1. Увійдіть як адміністратор.
2. Панель → вкладка **Новини** → блок **Автопублікація**.
3. Вкажіть **GitHub PAT** (classic scope `repo` — потрібен для `POST /repos/{owner}/{repo}/dispatches`).
4. Репозиторій: `miwt-dmvvt-ua/eis-portal-github`.
5. (Опційно) Publish secret = значення `secrets.PUBLISH_SECRET` у репозиторії.
6. **Зберегти налаштування GitHub** → **Опублікувати зараз**.

Що відбувається:

```
Браузер  --repository_dispatch-->  GitHub API
                                      │
                                      ▼
                              publish-config.yml
                                      │
                                      ▼
                         commit projects_config.json
                                      │
                                      ▼
                              GitHub Pages refresh
```

Альтернатива: **Експорт `projects_config.json`** → ручний commit.

> Token і secret зберігаються лише в `localStorage` вашого браузера.

## CI/CD (GitHub Actions)

| Workflow | Файл | Тригер | Concurrency |
| --- | --- | --- | --- |
| Build Tailwind CSS | `build-css.yml` | push (html/css) + manual | `build-css-{ref}` cancel-in-progress |
| Update News | `update-news.yml` | hourly cron + manual | `update-news` |
| Validate JSON | `validate.yml` | push/PR config files | `validate-{ref}` cancel-in-progress |
| Publish config | `publish-config.yml` | `repository_dispatch` type `publish-projects-config` | `publish-config` |

### Secrets (опційно)

| Secret | Призначення |
| --- | --- |
| `PUBLISH_SECRET` | Якщо задано — workflow вимагає той самий рядок у `client_payload.secret` |

### Локальні команди

```bash
# Новини
pip install requests beautifulsoup4
python scripts/fetch_news.py

# Деплой
./deploy.sh
```

### Збереження кешу та артефакти

* Tailwind: `cache/restore` → download → `cache/save` (збереження навіть при fail наступних кроків)
* pip: `setup-python` + hash `requirements.txt`
* Artifacts: лише failure або manual dispatch; `compression-level: 9`; без `index.html` у debug

### Інвалідація кешу

| Спосіб | Дія |
| --- | --- |
| Soft (Tailwind) | Підняти `CACHE_EPOCH` у `build-css.yml` + `warm-cache.yml` |
| Soft (pip) | Змінити `scripts/requirements.txt` |
| Hard | Actions → **Invalidate CI caches** (list / dry-run / delete) |

## Cache TTL і ліміти runners

| Ресурс | Ліміт | Як тримаємо «живим» |
| --- | --- | --- |
| **actions/cache** | Evict якщо **>7 днів** без доступу; **10 GB**/repo | `warm-cache.yml` кожні 3 дні + hourly news |
| **Artifacts** | `retention-days` 3–7 у workflow (стеля repo 1–90) | задано в yaml |
| **Hosted minutes** | Public repo: **безлімітно** | — |
| **Concurrency (Free)** | ≤ 20 jobs | наші concurrency groups |
| **Job timeout** | платформа 6 h; у нас 5–15 min | `timeout-minutes` |

Деталі: [`.github/CI-LIMITS.md`](.github/CI-LIMITS.md).

## Структура

| Файл | Призначення |
| --- | --- |
| `index.html` | SPA порталу |
| `assets/icons.js` | Локальні брендові іконки / емблема (`[data-emblem]`) |
| `projects_config.json` | Категорії та картки |
| `news.json` | Кеш новин для тікера |
| `src/input.css` | Вхід Tailwind (`@source` → `index.html`) |
| `dist/output.css` | Зібраний CSS |
| `scripts/fetch_news.py` | Парсер новин |
| `USER_GUIDE.md` | Детальна інструкція користування порталом |
| `.github/workflows/` | CI/CD |

## `repository_dispatch` — коротко

* Зовнішній клієнт (адмін-UI) викликає: `POST https://api.github.com/repos/OWNER/REPO/dispatches`
* Тіло: `{ "event_type": "publish-projects-config", "client_payload": { "config": {...}, "secret": "..." } }`
* Обмеження GitHub: payload ≤ **64 KB**, ≤ **10** top-level keys, лише **default branch**.
* Workflow на `main` валідує JSON і комітить файл під `github-actions[bot]`.
