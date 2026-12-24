from session_ui import locked
from time import sleep,monotonic
import sys
until=monotonic()+min(180,int(sys.argv[1]))
while locked() and monotonic()<until:sleep(3)
print('screen lock',locked())
