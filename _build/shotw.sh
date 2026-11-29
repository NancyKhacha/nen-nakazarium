#!/bin/bash
# Скриншот узкой ширины через iframe: bash _build/shotw.sh <путь> <ширина> <высота> <файл.png>
CH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PROFILE="${TMPDIR:-/tmp}/nkz-chrome-profile"
W=$2; [ "$W" -lt 600 ] && WW=600 || WW=$W
"$CH" --headless=new --disable-gpu --hide-scrollbars --user-data-dir="$PROFILE" \
  --force-prefers-reduced-motion --disable-features=LazyImageLoading,LazyFrameLoading --window-size="$WW,$3" --virtual-time-budget=20000 \
  --screenshot="$4" "http://localhost:8770/_build/frames/view.html?p=$1&w=$2&h=$3" >/dev/null 2>&1
/usr/local/bin/python3 -c "
from PIL import Image; im=Image.open('$4'); im.crop((0,0,$2,im.height)).save('$4')"
