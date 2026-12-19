cd /home/cap/deliveries/hypertext/format-preview/whole-face-01/review
set -eu -o pipefail
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$PWD/package:$PWD/scripts/pipeline"
PY=/home/cap/Code/Hypertext/.venv/bin/python
export FONTCONFIG_FILE=/home/cap/deliveries/hypertext/format-preview/whole-face-01/fonts.conf
export TMPDIR=/home/cap/deliveries/hypertext/format-preview/whole-face-01/tmp
mkdir -p "$TMPDIR"
nice -n 19 /home/cap/Code/Hypertext/.venv/bin/python -B -m pytest -p no:cacheprovider --disable-warnings -q --tb=short package/tests/test_{spacing_review,cost_indicator_visual_gate,lot_contract,lot_patterns,rarity_chip_gate,reference_pack_contract,stat_pip_visual_gate,tgc_frame_fit,visual_descriptors}.py -k "not watermark and not signing" 2>&1 | tee /home/cap/deliveries/hypertext/format-preview/whole-face-01/package-rerun.log | tail -n 25
