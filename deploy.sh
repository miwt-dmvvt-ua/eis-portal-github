#!/bin/bash
echo "=== Деплой ЄІС ДМВВТ на GitHub Pages ==="
git add .
git commit -m "Оновлення порталу ЄІС ДМВВТ"
git push origin main
echo "=== Готово! ==="
