set -e -o pipefail
B=/home/cap/deliveries/hypertext/format-preview
A=$B/whole-face-01
R=$A/review
W=$B/whole-face-03
D=$B/whole-face-04
PY=/home/cap/Code/Hypertext/.venv/bin/python
export PYTHONPATH="$R/package:$R/scripts/pipeline:$R/tools"
export PYTHONDONTWRITEBYTECODE=1
export FONTCONFIG_FILE="$D/fonts.conf"
export TMPDIR="$D/tmp"
src=$A/run-01
prev=$B/whole-face-02/inspection-02
cur=$W/run-03
cd "$R"
