set -eu
umask 077
d=/home/cap/deliveries/hypertext/playwright-check-20261219
mkdir -p "$d" "$d/tmp" "$d/config" "$d/cache"
cd "$d"
export TMPDIR="$d/tmp" XDG_CONFIG_HOME="$d/config" XDG_CACHE_HOME="$d/cache" PLAYWRIGHT_BROWSERS_PATH=/home/cap/.cache/ms-playwright
export NODE_PATH=/home/cap/.npm/_npx/6bcb61ec6d5aea22/node_modules
node check.cjs
