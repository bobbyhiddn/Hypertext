set -eu
export PYTHONDONTWRITEBYTECODE=1
for step in diagrams.py place.py refine.py census2.py sheet.py; do
 nice -n 19 python3 "$step"
done
sha256sum --quiet -c SHA256SUMS
