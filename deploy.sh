#!/usr/bin/env bash
# ==============================================================================
# 🚀 Автоматичний скрипт деплою ЄІС ДМВВТ на GitHub Pages
# ==============================================================================

set -e

echo "🌊 Ініціалізація деплою ЄІС ДМВВТ v7.0..."

# Перевірка наявності Git
if ! command -v git &> /dev/null; then
    echo "❌ Помилка: Git не встановлено. Будь ласка, встановіть Git."
    exit 1
fi

# Перевірка наявності index.html
if [ ! -f "index.html" ]; then
    if [ -f "index-v7.html" ]; then
        echo "📄 Перейменування index-v7.html на index.html..."
        cp index-v7.html index.html
    else
        echo "❌ Помилка: Файл index.html або index-v7.html не знайдено."
        exit 1
    fi
fi

# Перевірка наявності projects_config.json
if [ ! -f "projects_config.json" ] && [ -f "projects_config-v7.json" ]; then
    cp projects_config-v7.json projects_config.json
fi

# Ініціалізація Git якщо необхідно
if [ ! -d ".git" ]; then
    echo "📦 Ініціалізація нового Git-репозиторію..."
    git init
    git branch -M main
fi

# Запит URL репозиторію якщо ремоут ще не додано
if ! git remote | grep -q "^origin$"; then
    echo "🔗 Введіть URL вашого GitHub репозиторію (наприклад, https://github.com/USER/REPO.git):"
    read -r REPO_URL
    if [ -n "$REPO_URL" ]; then
        git remote add origin "$REPO_URL"
    else
        echo "⚠️ Зауваження: Remote origin не додано. Продовжуємо локально."
    fi
fi

# Індексація та коміт
echo "➕ Додавання файлів до Git..."
git add .
git commit -m "Deploy: Оновлення порталу ЄІС ДМВВТ v7.0 [Zero-API]" || echo "ℹ️ Немає нових змін для коміту."

# Пуш на GitHub
if git remote | grep -q "^origin$"; then
    echo "🚀 Відправка файлів на GitHub (main branch)..."
    git push -u origin main
    echo "✅ Успішно відправлено на GitHub!"
    echo "🌐 Зайдіть у репозиторій -> Settings -> Pages та увімкніть Build from branch: main / (root)"
else
    echo "💡 Локальний коміт створено. Додайте remote origin та виконай `git push -u origin main`."
fi
