#!/bin/sh
# Render a CV HTML file to a PDF with headless Chrome/Chromium and print the page count.
# Usage: render_pdf.sh <input.html> <output.pdf>
# Never overwrites: every CV version is a new file. Set CHROME=/path/to/chrome to pick a browser.
# Uses a throwaway profile: sharing your open Chrome profile makes headless Chrome hang.
set -eu
[ $# -eq 2 ] || { echo "usage: render_pdf.sh <input.html> <output.pdf>" >&2; exit 2; }
in=$1; out=$2
[ -f "$in" ] || { echo "no such file: $in" >&2; exit 1; }
[ -e "$out" ] && { echo "refusing to overwrite $out" >&2; exit 1; }

chrome=${CHROME:-}
if [ -z "$chrome" ]; then
  for c in "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
           "/Applications/Chromium.app/Contents/MacOS/Chromium" \
           "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge" \
           google-chrome google-chrome-stable chromium chromium-browser microsoft-edge; do
    if [ -x "$c" ] || command -v "$c" >/dev/null 2>&1; then chrome=$c; break; fi
  done
fi
[ -n "$chrome" ] || { echo "Chrome or Chromium not found; set CHROME=/path/to/browser" >&2; exit 1; }

abs=$(cd "$(dirname "$in")" && pwd)/$(basename "$in")
outabs=$(cd "$(dirname "$out")" && pwd)/$(basename "$out")
profile=$(mktemp -d)
trap 'rm -rf "$profile"' EXIT
"$chrome" --headless=new --disable-gpu --disable-extensions --no-first-run --user-data-dir="$profile" \
  --no-pdf-header-footer --print-to-pdf="$outabs" "file://$abs" 2>/dev/null &
pid=$!
i=0; while kill -0 $pid 2>/dev/null; do i=$((i+1)); [ $i -gt 60 ] && { kill $pid; echo "chrome timed out after 60s" >&2; exit 1; }; sleep 1; done
[ -s "$outabs" ] || { echo "no PDF written" >&2; exit 1; }
# Chrome writes page objects uncompressed, so counting them needs no PDF library.
python3 -c 'import re,sys; print("pages:", len(re.findall(rb"/Type\s*/Page(?![a-zA-Z])", open(sys.argv[1],"rb").read())))' "$outabs"
