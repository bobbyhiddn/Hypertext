"""Two-line quotes on REMEMBER and NAKED. Intact native runs at the original size."""
from stock import *
from action import ability
from learn import put
from audit import measure,issues
from verses import boxes
def gap_ink(im,b,tag,threshold):
 # Chebyshev separation. Include the entire neighboring stroke, even when
 # bounding boxes alone are a poor estimate on a wrapped line.
 m=mask(im.crop(b),threshold)
 l,t,r,d=translate(tag,-b[0],-b[1])
 for i in range(60):
  if m.crop((l-i,t-i,r+i,d+i)).getbbox():return i-1
 return 60
def tab(im,out,bounds,src,x,y,role,label):
 z=boxof(im,src,145)
 l,t,r,b=translate(z,x-z[0],y-z[1])
 clearance=gap_ink(out,bounds,[l,t,r,b],145)
 require(clearance>=4,role,clearance)
 pen=ImageDraw.Draw(out)
 pen.rounded_rectangle((l-8,t-4,r+8,b+1),4,fill='#FFF6DD',outline='#AE7636',width=2)
 z=put(im,out,src,x,y,label,role)
 return z,clearance
def check_frozen(k,im,out,pr,trim):
 c=wordcopy(k)
 taps=sorted([(b,len(z)) for b,z in components(im,(84,1285,107,1420),120) if len(z)>30],key=lambda p:p[0][1])
 require(len(taps)==3)
 facts=selected[k]['facts']
 trivia.verify(facts,c['TRIVIA_BULLETS'])
 fixed=[]
 for rec,p,b in [('nt', [262,953,956,1036],[214,655,670,705]),
                 ('languages',[82,1044,958,1234],[90,713,674,839]),
                 ('trivia',[84,1249,964,1453],[90,852,677,984])]:
  require(pixels(im.crop(p))==pixels(out.crop(p)),rec)
  if rec!='nt':require(pixels(pr.crop(b))==pixels(trim.crop(b)),rec,'trim')
  fixed.append(dict(role=rec,window=p,sha=pixels(im.crop(p))))
 # Preserve the verse's entire native imprint, including overruns near its rail.
 a=(78,954,957,1034)
 n=mask(im.crop(a),145);diff=ImageChops.difference(out.crop(a),im.crop(a))
 require(not ImageChops.multiply(n,diff.convert('L')).getbbox(),'NT stroke changed')
 a1=(86,655,674,704)
 d=ImageChops.difference(pr.crop(a1),trim.crop(a1))
 require(not ImageChops.multiply(mask(pr.crop(a1),125),d.convert('L')).getbbox(),'printed NT loss')
 for j,(q,nn) in enumerate(taps):
  limit=taps[j+1][0][1]-10 if j<2 else (1448 if k=='w013' else 1425)
  a=[109,q[1]-10,961,limit]
  q1=trimbox(a)
  require(pixels(trim.crop(q1))==pixels(pr.crop(q1)))
  require(sum(mask(im.crop(a),95).histogram()[255:])>1500)
  fixed.append(dict(role='fact-'+str(j+1),text=facts[j],window=a,bullet=q,ink=pixels(im.crop(a))))
 return fixed
def render(k,g,v,dy,ox=0,hshift=0,nshift=0):
 im,pr=original(k);c=wordcopy(k);out=im.copy();pen=ImageDraw.Draw(out)
 q=boxes(k)
 # The second quotation remains exactly at its source position.
 old=boxof(im,[79,820,955,901],145)
 nt=boxof(im,[78,953,957,1028],125)
 aend=data['entries'][k]['observation']['body']['box'][3]
 playgap=q['ot_label'][1]-aend
 stop=old[1]+dy-playgap-1
 pen.rectangle((53,635,980,951),fill='#FFF2D2')
 a=ability(out,k,g,v,stop)
 oq=put(im,out,[79,820,955,901],old[0]+ox,old[1]+dy,c['OT_VERSE_LINE'],'ot')
 ln=round((oq['dst'][3]+nt[1])/2)
 rule(pen,79,957,ln)
 source1=[405,788,630,820];source2=[405,922,630,951]
 f,oa=tab(im,out,[76,old[1]+dy,960,old[3]+dy],source1,86+hshift,old[3]+dy-26,'ot-title','OT VERSE')
 h,na=tab(im,out,[78,953,957,1028],source2,86+nshift,1001,'nt-title','NT VERSE')
 require(oa>=old[1]-f['src'][3] and na>=nt[1]-h['src'][3],k,'label air',oa,na)
 fields=[f,oq,h]
 checkroles(im,out,fields)
 areas=[[53,635,981,952],[74,996,259,1030]]
 ensure_area(im,out,areas)
 trim=cropprint(print_fit(out));ensure_trim(pr,trim,areas)
 fixed=check_frozen(k,im,out,pr,trim)
 air=[]
 for level,fn in [('native',list),('print',trimbox)]:
  req=[fn(q['ot_label'])[1]-fn([0,0,1,aend])[3],fn(q['nt_label'])[1]-fn(q['ot_body'])[3]]
  actual=[fn(oq['dst'])[1]-max(fn(box)[3] for box in a['marks']),fn(nt)[1]-fn(oq['dst'])[3]]
  require(all(e>=r for e,r in zip(actual,req)),k,level,'gap',actual,req)
  air.append([level,req,actual])
 audit=[measure(im,pr,out,trim,f) for f in fields]
 for row in a['records']:
  for item in row:require(trim.crop(trimbox(item['placed'])).getchannel('R').getextrema()[0]<120,item['word'])
 a.update(version='deck-03',card=k,gain=g,layout=v,source=edition[k],native=pixels(out),trim=pixels(trim),fixed=fixed,fields=fields,areas=areas,air=air,tab_clearance=[oa,na],audit=audit,approved=False,physical=None)
 return out,trim,a
if __name__=='__main__':
 for k in ['w013','w023']:
  for g in [15,20]:
   for v in 'DEF':
    try:
     im,tr,a=render(k,g,v,30)
     print(k,g,v,a['tab_clearance'],a['air'],issues(a['audit']))
    except ValueError as e:print('held',k,g,v,e)
