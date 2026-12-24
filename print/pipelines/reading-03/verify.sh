set -eu
cd /home/cap/deliveries/hypertext/reading-03
export PYTHONDONTWRITEBYTECODE=1
export TMPDIR="$PWD/checks/tmp"
mkdir -p "$TMPDIR"
export PLAYWRIGHT_BROWSERS_PATH=/home/cap/.hermit/primes/.workspaces/cap/beltbattles-artcat/ms-playwright
if test -f SHA256SUMS; then sha256sum --quiet -c SHA256SUMS; fi
nice -n 19 python3 -B check_hands.py
nice -n 19 python3 -B shelf.py
python3 -B bounds.py
nice -n 19 node browser.mjs
python3 -B receipt.py
if test -f SHA256SUMS; then sha256sum --quiet -c SHA256SUMS; fi
