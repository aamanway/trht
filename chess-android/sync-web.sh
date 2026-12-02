#!/usr/bin/env bash
# Копирует веб-версию из ../chess-school в APK и подключает локальные шрифты (офлайн).
set -euo pipefail
cd "$(dirname "$0")"
W=app/src/main/assets/www
cp ../chess-school/engine.js "$W/engine.js"
python3 - "$W" <<'PY'
import re, sys
w = sys.argv[1]
src = open('../chess-school/index.html', encoding='utf-8').read()
src = re.sub(r'\s*<link rel="(preconnect|manifest|apple-touch-icon|icon)"[^>]*>', '', src)
src = re.sub(r'<link rel="stylesheet" href="https://fonts\.googleapis\.com[^>]*>\s*', '', src)
src = src.replace('</title>', '</title>\n<link rel="stylesheet" href="fonts/fonts.css">', 1)
open(f'{w}/index.html', 'w', encoding='utf-8').write(src)
PY
echo "web assets synced"
