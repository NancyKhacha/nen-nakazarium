#!/bin/bash
# Полностраничные скриншоты локального сайта безголовым Chrome (отдельный профиль).
# usage: bash _build/shot.sh <путь, например glava-1/> <ширина> <высота> <файл.png>
CH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PROFILE="${TMPDIR:-/tmp}/nkz-chrome-profile"
"$CH" --headless=new --disable-gpu --hide-scrollbars --user-data-dir="$PROFILE" \
  --force-prefers-reduced-motion --disable-features=LazyImageLoading,LazyFrameLoading --window-size="$2,$3" --virtual-time-budget=20000 \
  --screenshot="$4" "http://localhost:8770/$1" >/dev/null 2>&1
