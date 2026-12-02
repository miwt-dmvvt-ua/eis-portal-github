#!/bin/bash
echo "=== ЄІС ДМВВТ: Автоматичний деплой на GitHub Pages ==="

if [ ! -f "projects_config.json" ]; then
    echo "❌ Помилка: projects_config.json не знайдено!"
    exit 1
fi

git init
git add .
git commit -m "Оновлення ЄІС ДМВВТ $(date +'%Y-%m-%d %H:%M:%S')"
git branch -M main
git push origin main --force

echo "✅ Деплой успішно виконано!"
