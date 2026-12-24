from live_images import *
def match(t,depth=16):
 r=role(t)
 if r in ('document web','document frame','entry','text','alert','notification','menu','tool tip','dialog','table','tree','label','icon','image'):return
 if r in ('button','push button','toggle button','list item','page tab','panel','grouping','list','section','radio button','window','frame','filler'):
  title=name(t)
  if 'Hypertext' in title and 'Firefox' not in title:yield t
 if depth:
  for c in kids(t):yield from match(c,depth-1)
def matches():
 return [t for a in kids(REG) if name(a)=='plasmashell' for t in match(a)]
def inspect_focus():
 w=window()
 d=editor()
 print(uri(d),flags(w),flags(d))
 for p,r,n,t in scan(d):
  if state(t,12) or n in ['Back to Game','Sell','Download','Make','Untitled Small Stout Tarot Insert'] and r=='link':
   print(r,n[:48],flags(t),tuple(map(int,call(t,'GetExtents',dbus.UInt32(1),interface='Component'))))
 print('matched',[(role(t),flags(t),action(t) if role(t) in ('button','push button','toggle button') else '', 'Chromium' in name(t)) for t in matches()])
if __name__=='__main__':
 with live():inspect_focus()
