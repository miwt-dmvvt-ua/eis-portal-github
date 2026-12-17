#!/bin/bash
set -e

echo "=== Автоматичний деплой ЄІС ДМВВТ ==="

if [ -x "./.tools/tailwindcss" ] && [ -f "./src/input.css" ]; then
  mkdir -p ./dist
  ./.tools/tailwindcss -i ./src/input.css -o ./dist/output.css --minify
elif command -v tailwindcss >/dev/null 2>&1 && [ -f "./src/input.css" ]; then
  mkdir -p ./dist
  tailwindcss -i ./src/input.css -o ./dist/output.css --minify
fi

git add .
if git diff --staged --quiet; then
  echo "Змін для коміту немає."
  exit 0
fi

git commit -m "Оновлення порталу ЄІС ДМВВТ"
git push origin main
echo "Деплой завершено! Сайт оновиться на GitHub Pages через 1-2 хвилини"
