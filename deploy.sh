#!/bin/bash
echo "=== Автоматичний деплой ЄІС ДМВВТ ==="
git add .
git commit -m "Оновлення порталу ЄІС ДМВВТ"
git push origin main
echo "Деплой завершено! Сайт оновиться на GitHub Pages через 1-2 хвилини"
