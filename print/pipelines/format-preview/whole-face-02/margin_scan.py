from common import *
def lettering(im,x,y,X,Y,cut=156):
 # Exclude gold outside type. Keep even dark punctuation including detached marks.
 area=im.crop((x,y,X,Y))
 q=Image.frombytes('L',area.size,bytes(0 if r<cut and r-b<58 else 255 for r,g,b in area.get_flattened_data()))
 return [[(a+x,b+y) for a,b in p] for p in components(q,1) if any(im.getpixel((a+x,b+y))[0]<74 for a,b in p)]
def lim(k,im):
 for reg in [(71,787,965,900),(71,918,965,1031),(70,1248,966,1449)]:
  blobs=lettering(im,*reg)
  print(k,reg,Counter(max(y for x,y in p)+1 for p in blobs if height(bb(p))>=13).most_common(10),[bb(p) for p in blobs if height(bb(p))>42 or min(x for x,y in p)<76 or max(x for x,y in p)>958][:8])
  merged=sorted([q for p in blobs for q in p]);print(bb(merged),[(a+reg[1],b+reg[1]) for a,b in spans([y not in set(j for i,j in merged) for y in range(reg[1],reg[3])]) if b>a])
 return
if __name__=='__main__':
 for k in ['w006','w023','w013','w054']:
  im=source(k);lim(k,im)
  print('R min',[(a,b,min(im.crop((115,a,915,b)).getchannel('R').getextrema())) for a,b in [(648,656),(780,792),(895,905),(910,920),(1026,1039),(1039,1055)]])
  print('corners at mid')
  for x in [88,110,408,518,770]:
   print(x,' '.join(str(a+1418)+'-'+str(b+1418) for a,b in spans([im.getpixel((x,y))[0]<182 for y in range(1418,1466)])))
 print('conditions',[(k,v['15'].get('room'),v['20'].get('room')) for k,v in fixed90.items() if min(v['15'].get('room',30),v['20'].get('room',30))<4])
