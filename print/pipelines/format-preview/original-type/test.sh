set -e
export PLAYWRIGHT_BROWSERS_PATH=/home/cap/.hermit/primes/.workspaces/cap/beltbattles-artcat/ms-playwright; 
if [ "$1" = served ]; then url=http://127.0.0.1:7778/hypertext/; fi
python3 confirm.py "$1"
nice -n 19 node test.mjs $url
nice -n 19 node verify.mjs $url
nice -n 19 node links.mjs $url
nice -n 19 node inspect.mjs $url > checks/inspect-$1.txt
tail -1 checks/inspect-$1.txt
