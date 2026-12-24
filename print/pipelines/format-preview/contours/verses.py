from spacing import *
def info(k):
 im=get(k,True);out=[]
 for name,hd,body in [('OT',(355,786,680,821),(79,818,957,900)),('NT',(355,916,680,952),(79,949,957,1032))]:
  title=ink(im,hd,153)
  box=ink(im,body,153)
  q=im.crop(body).convert('L')
  gaps=[(a+body[1],b+body[1]) for a,b in spans([not z for z in dark(q,147).getprojection()[1]])]
  units=[(l+body[0],t+body[1],r+body[0],b+body[1]) for c in components(q,148) for l,t,r,b in [bb(c)]]
  actual=[u for u in units if height(u)>=14]
  centers=Counter(b for l,t,r,b in actual)
  lines=[height(z) for z in units]
  out.append([name,title,box,gaps,centers.most_common(5),max(lines)])
 return out
if __name__=='__main__':
 sel=['w013','w056','w085','w005','w035','w057','w084','w021']
 sheet=Image.new('RGB',(1830,4*282),'white')
 for i,k in enumerate(sel):
  im=get(k,True)
  print(k,info(k))
  x=i//4*915;y=i%4*282
  ImageDraw.Draw(sheet).text((x+7,y+1),k,fill='black')
  sheet.paste(im.crop((64,778,976,1041)),(x,y+16))
 sheet.save('verses.png')
