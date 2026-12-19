set -eu
if [ "$1" = served ]; then
 set -- http://127.0.0.1:7778/hypertext/
 mode=served
else
 test "$1" = local
 set --
 mode=local
fi
bash local.sh browser.mjs "$@"
bash local.sh history.mjs "$@"
bash local.sh capture.mjs "$@"
python3 -B pixels.py "$mode"
pdfimages -list "checks/$mode/print-check.pdf" | awk 'NR==3{print; if ($4!=1500 || $5!=2100 || $13!=600 || $14!=600) exit 1} END{if (NR!=3) exit 1}'
