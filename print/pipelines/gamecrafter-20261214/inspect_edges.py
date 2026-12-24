from measure_air import *
for i in range(1,91):
 im=Image.open(Path('build01')/f'w{i:03}.png')
 a=edges(i)
 def cuts(x,r,y,t,threshold,op):
  s=im.getchannel('R').crop((x,y,r,t))
  return [(u+y,v+y) for u,v in runs([op(s.crop((0,j,s.width,j+1)).getextrema(),threshold)for j in range(t-y)]) if v-u>=2]
 # Inside the decorative rule
 bot=cuts(108,328,1026,1079,92,lambda v,t:v[1]<t)
 head=cuts(713,733,49,92,90,lambda v,t:v[1]>t)
 number=cuts(119,147,54,92,125,lambda v,t:v[0]<t)
 if i<4 or a[0]not in [1027,1030] or len(a[5])<2 or a[5][-1][0]>190 or len(a[7])<4 or not a[8]:print(i,number,head,bot,a[5:8])
S=Path('../print-prep-03/run01/frame')
for i in range(1,31):
 im=Image.open(S/f'l{i:03}.png')
 print(i,[q for q in bands(im,98,732,685,815,122)if q[1]-q[0]>=16],end='; ')
print()
