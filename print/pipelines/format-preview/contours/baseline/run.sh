#!/bin/bash
set -eu
cd /home/cap/Code/Hypertext/.worktrees/christmas-2026
export PYTHONDONTWRITEBYTECODE=1
nice -n 19 /home/cap/Code/Hypertext/.venv/bin/python -B /home/cap/deliveries/hypertext/format-preview/contours/baseline/audit.py
nice -n 19 /home/cap/Code/Hypertext/.venv/bin/python -B /home/cap/deliveries/hypertext/format-preview/contours/baseline/lock.py
nice -n 19 /home/cap/Code/Hypertext/.venv/bin/python -B /home/cap/deliveries/hypertext/format-preview/contours/baseline/regress.py
cd /home/cap/deliveries/hypertext/format-preview/contours/baseline
sha256sum --quiet -c CONTROL.sha256
echo 'Offline controls passed'
