#!/bin/bash
echo "🚀 Розпочинаємо автоматичний деплой ЄІС ДМВВТ на GitHub..."
git add .
git commit -m "Оновлення ЄІС ДМВВТ (Авторизація адміністратора)"
git push origin main
echo "✅ Деплой успішно виконано!"
