set -e -o pipefail
export PYTHONDONTWRITEBYTECODE=1
W=/home/cap/deliveries/hypertext/format-preview/whole-face-03
R=/home/cap/deliveries/hypertext/format-preview/whole-face-01
D=/home/cap/deliveries/hypertext/format-preview/whole-face-02
P=$R/review
export PYTHONPATH="$P/package:$P/scripts/pipeline:$P/tools"
export FONTCONFIG_FILE="$W/fonts.conf"
export TMPDIR="$W/tmp"
