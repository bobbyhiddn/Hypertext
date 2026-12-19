from live_images import *
def details(w):
 d=doc(w)
 u=urlsplit(uri(d))
 a=call(d,'GetAttributes',interface='Document')
 print('mime',str(a.get('MimeType'))[:34],'secure',u.scheme=='https','game domain',u.hostname and (u.hostname=='thegamecrafter.com' or u.hostname.endswith('.thegamecrafter.com')),'s3',u.hostname and u.hostname.endswith('.amazonaws.com'),'s3 bucket recognized',bool(re.search(r'thegamecrafter|^tgc|gamecrafter',u.path.split('/')[1].lower() if '/' in u.path else '')),'expected title',all(s in name(d) for s in ['3525','4725']),'child roles',[role(t) for t in kids(d)[:4]],'eligible',media(d),'states',flags(d))
 if str(a.get('MimeType')).startswith('image/') and u.scheme=='https' and all(s in name(d) for s in ['3525','4725']):
  print('printer image host',u.hostname if u.hostname and re.fullmatch(r'[a-z0-9.-]{3,78}',u.hostname) else 'other')
  print('image UI',[(role(t),flags(t),action(t)) for t in kids(d) if role(t)=='image'])
if __name__=='__main__':
 with live():
  pids=dedicated()
  for a in kids(REG):
   if name(a).lower() in ('chromium','chromium-browser','google chrome') and pid(a) in pids:
    for w in kids(a):
     if role(w)=='frame' and state(w,25) and ('Hypertext' in name(w) or all(s in name(w) for s in ['3525','4725'])):
      print('matched',flags(w))
      details(w)
