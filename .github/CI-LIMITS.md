# GitHub Actions — limits & cache invalidation (EIS)

## Cache TTL & size

| Параметр | Default | YAML? |
|----------|---------|-------|
| TTL після last access | **7 днів** | Ні (repo/org policy) |
| Розмір / repo | **10 GB** free | Admin може підняти (платно) |
| Eviction | LRU | Авто |

## Інвалідація кешу

| Спосіб | Коли | Як |
|--------|------|-----|
| **Soft** | зміна Tailwind / «скинути» CLI cache | Підняти `CACHE_EPOCH` у `build-css.yml` і `warm-cache.yml` (однакове значення) |
| **Auto (pip)** | зміна залежностей | Редагувати `scripts/requirements.txt` → новий hash у key |
| **Auto (TTL)** | немає доступу >7 днів | GitHub сам видаляє |
| **Hard** | зіпсований cache / звільнити місце | Workflow **Invalidate CI caches** (`invalidate-cache.yml`) або UI Actions → Caches → Delete |

Hard delete API:

```http
DELETE /repos/{owner}/{repo}/actions/caches?key={key}
DELETE /repos/{owner}/{repo}/actions/caches/{cache_id}
```

Потрібен `permissions: actions: write`.

Ключі EIS:

- Tailwind: `Linux-tailwind-v4.3.5-e{CACHE_EPOCH}`
- pip: формує `setup-python` з hash `scripts/requirements.txt`

## Artifacts (optimized)

| Artifact | When | days | Notes |
|----------|------|------|-------|
| `dist-output-css` | manual dispatch only | 3 | CSS already committed on push |
| `css-build-debug` | failure only | 3 | `input.css` + `output.css` only (no index.html) |
| `news-json` | manual dispatch only | 2 | news committed on schedule |
| `news-fetch-debug` | failure only | 5 | `news.json` + requirements |

All uploads use `compression-level: 9`.

## Hosted runner limits (public repo)

| Ліміт | Значення |
|-------|----------|
| Minutes | **Unlimited** (standard runners) |
| Concurrent jobs (Free) | 20 (macOS ≤ 5) |
| Job max | 6 hours |
| Workflow max | 35 days |
| Matrix jobs / run | ≤ 256 |
| Re-runs / workflow run | ≤ 50 |
| Cache / repo | 10 GB free |
| Artifact retention (public) | 1–90 days (repo setting) |

## EIS job budgets

| Workflow | timeout-minutes |
|----------|-----------------|
| warm-cache | 5 |
| invalidate-cache | 5 |
| validate | ~default |
| build-css | 10 |
| update-news | 15 |
| publish-config | ~default |

## Keep-alive

- `update-news.yml` — щогодини (pip)
- `warm-cache.yml` — кожні 3 дні (Tailwind + pip)
