from render_parchment import *
def montage(target,inputs,width=3):
 sample=Image.open(inputs[0]).convert('RGB')
 w,h=sample.size
 sheet=Image.new('RGB',((w+12)*width+12,(h+12)*((len(inputs)+width-1)//width)+12),'#101727')
 for i,path in enumerate(inputs):
  im=Image.open(path).convert('RGB')
  assert sample.size==im.size
  sheet.paste(im,(12+(i%width)*(w+12),12+(i//width)*(h+12)))
 sheet.save(target,dpi=(300,300))
def nudge(k):
 im,z,T,roles,m=placement(k);old=c.cropprint(c.print_fit(im))
 print(k,[(r['role'],r['dst']) for a,r in roles if r['group']==1 and r['role'].startswith('v1.3')],m['lines'][0])
 for step in range(1,5):
  for dy in range(-step,step+1):
   for dx in range(-step,step+1):
    if max(abs(dx),abs(dy))!=step:continue
    orig=arrangement
    def amend(kk):
     im,z,T,roles,m=orig(kk)
     for a,r in roles:
      if r['role'].startswith('v1.3.'):r['dst']=list(c.translate(r['dst'],dx,dy))
     m['lines'][0]['rows'][3]=list(c.translate(m['lines'][0]['rows'][3],dx,dy))
     return im,z,T,roles,m
    placement.__globals__['arrangement']=amend
    try:
     out,tr,rec=draw(k)
     print('Pass',dx,dy,[t['print']for t in rec['checks'] if t['role'].startswith('v1.3.')])
     tr.save(D/'trials/w021.png');return
    except Exception as e:print(dx,dy,str(e)[:125])
    finally:placement.__globals__['arrangement']=orig
if __name__=='__main__':
 nudge('w021')
 montage(D/'test.png',[D/('trials/w%03d.png'%i)for i in [6,20,90]])
