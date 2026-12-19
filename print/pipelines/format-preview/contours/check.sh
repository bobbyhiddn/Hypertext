#!/bin/bash
set -eu
cd /home/cap/deliveries/hypertext/format-preview/contours
export PYTHONDONTWRITEBYTECODE=1
for step in fit3.py verify3.py contacts.py ribbon_check.py tally.py reject.py book.py printcheck.py; do
  nice -n 19 python3 -B "$step"
done
sha256sum --quiet -c SHA256SUMS
echo 'Study 03 passed. Measurement only.'
