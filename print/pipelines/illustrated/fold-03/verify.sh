set -eu
cd /home/cap/deliveries/hypertext/illustrated/fold-03
export PYTHONDONTWRITEBYTECODE=1
python3 -B adapt.py
a=${1:-first}
b=${2:-second}
for name in "$a" "$b"; do
    export PROOF_RUN="$name"
    python3 -B -c 'from edition import output; output().mkdir(exist_ok=False)'
    for program in make press evidence checks accept compare; do
        python3 -B "$program.py"
    done
done
python3 -B together.py "$a" "$b"
if test -f SHA256SUMS; then sha256sum --quiet -c SHA256SUMS; fi
