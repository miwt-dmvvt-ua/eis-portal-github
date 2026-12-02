#!/usr/bin/env bash
# Deploy script
set -e
echo "🚀 Deploying to GitHub Pages..."
git add .
git commit -m "Оновлення сайту ЄІС ДМВВТ $(date +'%Y-%m-%d %H:%M:%S')" || true
git push origin main || true
echo "✅ Done!"
