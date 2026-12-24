cd /home/cap/deliveries/hypertext/format-preview/whole-face-01/review
set -e -o pipefail
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$PWD/package:$PWD/scripts/pipeline:$PWD/tools"
export FONTCONFIG_FILE=/home/cap/deliveries/hypertext/format-preview/whole-face-03/fonts.conf
export TMPDIR=/home/cap/deliveries/hypertext/format-preview/whole-face-03/tmp

nice -n 19 /home/cap/Code/Hypertext/.venv/bin/python -B -m pytest -p no:cacheprovider --disable-warnings -q --tb=short package/tests/test_{spacing_precision,spacing_limits,spacing_review,cost_indicator_visual_gate,lot_contract,lot_patterns,rarity_chip_gate,reference_pack_contract,stat_pip_visual_gate,tgc_frame_fit,visual_descriptors}.py -k "not watermark and not signing"
