"""Slot geometry in native pixels. The five grouped recipes have their own captions."""
from stock import *
def margin(b,p=1):
 l,t,r,d=b;return [l-p,t-p,r+p,d+p]
def typed(im,out,k,g,q,s):
 dx=[round(v-u) for v,u in zip(q['center_x'],q['origin_x'],strict=True)]
 dy=q['move_y']
 t,b=q['icon_bounds'];a,y=q['lower_bounds']
 crown=q['crown_limits'];srcsign=data['entries'][k]['observation']['plus']
 src=rough[k]['15']['row']['source_labels']
 types=edition[k]['rules']['composition']
 require(len(types)==len(dx)==len(src) and (dy==0 or k=='l027'))
 # Each area is lifted from the actual source, with integer shifts for all symbols.
 # The paper under it comes from blank rows between this very diagram's rules.
 field=[96,t-3,942,965 if k=='l027' else y+3]
 require(im.crop((96,t-7,942,t-3)).getchannel('R').getextrema()[0]>168)
 paper=im.crop((96,t-7,942,t-3)).resize((846,field[3]-field[1]),Image.Resampling.BICUBIC)
 need=mask(im.crop(field),152)
 claimed=Image.new('L',need.size)
 def assign(region):
  local=translate(region,-field[0],-field[1])
  require(not claimed.crop(local).getbbox(),k,'double ownership',region)
  claimed.paste(255,tuple(local))
 # Clean only displaced ink. Unmasked parchment retains the original grain.
 wash=mask(im.crop(field),192).filter(ImageFilter.MaxFilter(5))
 out.paste(paper,tuple(field[:2]),wash)
 plates=[];row=[];clear=[]
 for j,(l,r) in enumerate(crown):
  for name,u,v in [('crown',t,b),('base',a,y)]:
   bounds=margin([l,u-dy,r,v-dy])
   assign(bounds)
   plates.append(move(im,out,bounds,dx[j],dy,name+str(j+1),types[j]))
   x0,y0,x1,y1=plates[-1]['dst']
   require(q['rim'][0]+7<=x0 and x1<=q['rim'][1]-7,(k,name,j,'edge'))
 # Translate a complete plus. CHORUS uses the first intact sign twice.
 use=0
 for j,(label,x) in enumerate(zip(types,q['center_x'],strict=True)):
  if src[j] is not None:
   box=spacer(im,src[j],152,False)
   assign(box)
   w=(box[2]-box[0])*s;h=(box[3]-box[1])*s
   tag=text_asset(im,out,box,x-w/2,q['center_y']-h/2,s,False,'slot-'+str(j+1),label)
   row.append(tag)
   clear.extend([tag['dst'][1]-b,a-tag['dst'][3]])
   require(min(clear)>=4,(k,g,'row vertical',clear))
  else:require(k=='l027' and j in (5,6) and label=='PAIR')
  if j+1==len(dx):break
  patch=k=='l019' and j==3
  origin=0 if patch else use
  z=srcsign[origin]
  if not patch:
   assign(margin(z));use+=1
  x=q['sign_x'][j]
  mark=move(im,out,margin(z),round(x-(z[0]+z[2])/2),dy,'plus-'+str(j+1),'+')
  mark.update(donor=origin+1,restored=patch)
  row.append(mark)
 require(use==len(srcsign))
 if k=='l027':
  h=q['pair'];require(dx[5]==dx[6] and h['span']==[6,7])
  bar=[689,907,905,931];assign(margin(bar))
  handle=move(im,out,margin(bar),dx[5],dy,'brace','6+7')
  require(max(abs(a-b) for a,b in zip(handle['dst'],margin(h['brace'])))<=.5,k,handle['dst'],h['brace'])
  plates.append(handle)
  box=spacer(im,h['source'],152,False);assign(box)
  pos=h['caption'];lab=text_asset(im,out,box,(handle['dst'][0]+handle['dst'][2]-s*(box[2]-box[0]))/2,pos[1],s,False,'pair','PAIR')
  require(lab['dst'][1]-handle['dst'][3]>=4 and h['rail']-lab['dst'][3]>=4)
  require(abs(sum(lab['dst'][::2])-sum(handle['dst'][::2]))<=3)
  plates.append(lab)
 miss=ImageChops.subtract(need,claimed);require(not miss.getbbox(),k,'unowned diagram ink',miss.getbbox())
 if k in ("l027","l028"):
  from register import tune
  tune(im,out,plates+row)
 air=[gaps(f['dst'],r['dst']) for f,r in pairwise(row)]
 require(min(air)>=4,k,'horizontal',air)
 return plates+row,[field],dict(horizontal=air,vertical=clear,shift=dx,dy=dy)
def grouped(im,out,k,g,q,s):
 sel=edition[k]['rules']['recipe']['groups']
 marks=[];areas=[]
 # Original pluses, braces and corners remain at their original coordinates.
 for j,b in enumerate(data['entries'][k]['observation']['plus']):
  marks.append(move(im,out,b,0,0,'plus-'+str(j+1),'+'))
 for j,(cap,group,brace) in enumerate(zip(q['captions'],sel,q['braces'],strict=True)):
  if brace:marks.append(move(im,out,brace,0,0,'brace-'+str(j+1),str(cap['slots'])))
  require(group['caption']==cap['text'] and group['count']==cap['slots'][1]-cap['slots'][0]+1)
  box=spacer(im,cap['source'],152,False)
  area=margin(box,3);areas.append(area)
  m=mask(im.crop(area),175)
  erase(out,area,m)
  dst=cap['caption']
  lab=text_asset(im,out,box,*dst[:2],s,False,'caption-'+str(j+1),cap['text'])
  require(q['rail']-lab['dst'][3]>=4)
  if brace:require(lab['dst'][1]-brace[3]>=4)
  lab['slots']=cap['slots'];marks.append(lab);areas.append(margin(lab['dst'],3))
 return marks,areas,dict(horizontal=[q['sign_air']],vertical=[c['air'] for c in q['captions']])
def diagram(im,out,k,g):
 q=lots[k][str(g)]['diagram']
 require(q['feasible'])
 s=1+g/100
 z,areas,air=(typed if 'center_x' in q else grouped)(im,out,k,g,q,s)
 rigid(im,out,z);guard_records(z)
 return z,areas,air
if __name__=='__main__':
 for k in ['l019','l027']+[i for i in lots if i not in ('l019','l027')]:
  im=original(k)[0]
  for g in [20,15]:
   try:
    out=im.copy();r,a,q=diagram(im,out,k,g);ensure_area(im,out,a)
    if k in ('l019','l027'):print('result',k,g,q)
   except Exception as e:print('hold',k,g,e)
