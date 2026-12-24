set -eu
umask 077
d=/home/cap/deliveries/hypertext/playwright-check-20261219
cd "$d"
mkdir -p "$d"/{tmp,config,cache,home,local}
export HOME="$d/home" TMPDIR="$d/tmp" XDG_CONFIG_HOME="$d/config" XDG_CACHE_HOME="$d/cache" XDG_DATA_HOME="$d/local" PLAYWRIGHT_BROWSERS_PATH=/home/cap/.cache/ms-playwright
export NODE_PATH=/home/cap/.npm/_npx/6bcb61ec6d5aea22/node_modules
export XDG_RUNTIME_DIR="$(mktemp -d "$d/v.XXXXXX")"
export XDG_SESSION_TYPE=wayland
unset DISPLAY WAYLAND_DISPLAY WAYLAND_SOCKET DBUS_SESSION_BUS_ADDRESS SESSION_MANAGER
cat > "$XDG_RUNTIME_DIR/session.conf" <<EOF
<busconfig>
 <type>session</type>
 <listen>unix:path=$XDG_RUNTIME_DIR/bus</listen>
 <auth>EXTERNAL</auth>
 <policy context="default">
  <allow own="*"/>
  <allow send_destination="*"/>
  <allow receive_sender="*"/>
 </policy>
</busconfig>
EOF
timeout 40 dbus-run-session --config-file="$XDG_RUNTIME_DIR/session.conf" -- bash -eu -c '
kwin_wayland --virtual --width 1280 --height 800 --socket pw-check --no-global-shortcuts --no-kactivities > "$XDG_RUNTIME_DIR/window.log" 2>&1 &
winpid=$!
stop_test_compositor() {
  if kill -0 "$winpid" 2>&1; then kill -TERM "$winpid"; fi
  wait "$winpid" || true
}
trap stop_test_compositor EXIT
for tick in {1..80}; do
 if test -S "$XDG_RUNTIME_DIR/pw-check"; then break; fi
 if ! kill -0 "$winpid"; then break; fi
 sleep 0.1
done
if ! test -S "$XDG_RUNTIME_DIR/pw-check"; then tail -n 10 "$XDG_RUNTIME_DIR/window.log"; exit 1; fi
export WAYLAND_DISPLAY=pw-check
node check.cjs --window
'

