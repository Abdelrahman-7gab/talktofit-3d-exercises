#!/bin/sh
# look.sh out.png "ids=...&n=6" [width] [height]
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --user-data-dir="${TMPDIR:-/tmp}/sheet-$$" --hide-scrollbars --use-angle=metal --enable-unsafe-swiftshader --window-size="${3:-1800},${4:-760}" --virtual-time-budget=60000 --timeout=60000 --screenshot="$1" "http://localhost:5310/sheet.html?$2" >/dev/null 2>&1
