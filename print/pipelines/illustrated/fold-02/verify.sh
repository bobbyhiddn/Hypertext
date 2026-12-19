set -eu
export PYTHONDONTWRITEBYTECODE=1
python3 make.py
python3 press.py
python3 evidence.py
python3 checks.py
python3 accept.py
if test -f SHA256SUMS; then sha256sum --quiet -c SHA256SUMS; fi
