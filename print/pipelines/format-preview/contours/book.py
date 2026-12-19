"""A US Letter comparison in four plates. The only faces are existing trim images."""
from palette import *
from ribbon_check import study
from verify3 import new
unit=scale*72/300
def trial(k,n,x,y):
 z=new[k][str(n)];a,b=z['area'];f=1+n/100
 rect(x,y,180,40,'#FAE9C7')
 for rgb,X,Y,ratio in extracts(k,n,z):
  assert ratio==f
  left=x+90+(X-518)*unit;top=y+20+(Y-(a+b)/2)*unit;w=rgb.width*unit*f
  assert x+10<=left and left+w<=x+170 and y<=top and top+rgb.height*unit*f<=y+40
  picture(rgb,left,top,w,'spacing',k+'+'+str(n))
def label(x,y,s,col=green):
 put(x+90,y,s,'B',12.3,col,178,'center')
def plate1():
 start(1,'Room between the lines','The Christmas cards are actual size. Below each one, compare the same lettering at two larger sizes.')
 for k,x in zip(['w013','w056','w085'],xs):
  face(k,x)
  for n,y in [(15,396),(20,468)]:
   label(x,y-8,'+%d%%    /    %d lines'%(n,len(new[k][str(n)]['lines'])),green if n==15 else navy)
   trial(k,n,x,y)
 line(24,526,588,526)
 for x,title,note in zip(xs,['Remember','Ascend','Stranger'],[
   '“Pages” ends the middle line. The action starts on the last line. Both sizes use all the available vertical space.',
   'Three lines become four at +20%. Look at the p in “top” near the bottom edge of the original. It needs space above the gold rule.',
   'At +15% a little less space between words keeps two lines. At +20% the break after “Tower” gives each sentence a fresh start.']):
  put(x,549,title,'B',15,navy,180)
  assert block(x,568,note,176,11.5,14.25)<=641
 rect(24,650,564,44,tea)
 put(36,669,'Start at +15%','B',14,green,142)
 put(36,684,'A layout recommendation','I',10.8,green,150)
 assert block(178,668,'Both sizes have the same 17 exceptions. The smaller increase leaves more room around the text on crowded cards.',398,11.7,14.2)<=686
 end('Check the ruler before comparing. The pale strips show the original lettering at card scale. The backgrounds are diagnostic paper. The complete cards above them are unchanged.')
def ribbon_sample(k,n,x,y):
 im=get(k);q=study(k,n)
 w=q['inner_span']*.24;f=1+n/100;sy=f*.24
 rect(x+90-w/2,y,w,30,wine)
 # Keep every component at exactly the same uniform enlargement.
 xx=x+90-q['line_widths'][0]*.12
 for r in q['parts']:
  m=im.crop(r)
  picture(m,xx,y+9.3-m.height*sy/2,m.width*sy,'reward',k+'+'+str(n))
  xx+=m.width*sy+8*.24
 m=im.crop(q['portion'])
 picture(m,x+90-m.width*sy/2,y+20.7-m.height*sy/2,m.width*sy,'reward',k+'+'+str(n))
def plate2():
 start(2,'Keep both rewards together','When you record a Portion, only you earn Letters. Use the first value as a visitor and the second as owner.')
 for k,x in zip(['l002','l019','l027'],xs):
  face(k,x)
  for n,y in [(15,396),(20,454)]:
   label(x,y-8,'+%d%%    /    %.2f in'%(n,study(k,n)['inner_span']/300),green if n==15 else navy)
   ribbon_sample(k,n,x,y)
 put(24,510,'The two-line reward needs a wider center','B',16,navy)
 assert block(24,530,'The current writing area is 1.69 inches wide. The new samples use 1.84 and 1.92 inches. Both leave less room for the ribbon ends. All 30 Lots need a check of the finished scrollwork.',564,11.8,15)<=551
 line(24,562,588,562)
 for x,k,t in [(24,'l019','CHORUS'),(216,'l023','JUBILEE')]:
  label(x,583,t+'    /    detail',red if k=='l019' else green)
  picture(get(k,True).crop((520,754,766,904)),x+4,594,170,'detail',k)
 put(408,584,'One missing sign','B',15,red,180)
 assert block(408,604,'CHORUS still needs both ADJECTIVEs. The original has no plus between them. Compare the same pair in JUBILEE. All 170 slot positions match the recipes.',175,11.5,14)<=698
 end('These reward samples preserve both complete lines. Only the lettering and available center width are shown. The enlarged details below explain the missing sign.')
def plate3():
 start(3,'Where letters meet','The lower stroke of one letter can belong to the same patch of ink as the letter below it.')
 for x,k,b,title,note in zip(xs,['w003','w004','w052'],[(261,683,343,742),(871,683,953,742),(219,683,301,742)],
   ['Mighty','Scatter','Hover'],['The p in “player” touches the l in “Sheol.” Two other letters meet the next line as well.','The p in “up” meets the h in “has.” Moving either line on its own would tear a stroke.','The dot over the i in “in” touches the p above it. A line break would carry the dot away.']):
  face(k,x);label(x,389,title+'    /    enlarged detail',gold)
  picture(get(k,True).crop(b),x+15,399,150,'detail',k)
  assert block(x+2,528,note,176,11.3,14.1)<=578
 line(24,596,588,596)
 put(24,619,'Seventeen faces still need work','B',16,navy)
 assert block(24,640,'Joined lines affect Mighty, Scatter, Confuse, Name, Descend, Keeper, Ark, Naked, Righteous, Messenger, Redeemer, Dove, One and Perfect. Hover has the dot issue. Destroyer has two uncertain contacts. Chorus needs a plus sign.',564,11.7,15)<=690
 end('These are Christmas originals and enlarged details. All 16 Word blocks stay intact. An enlarged detail cannot establish that the text fits on a card.')
def plate4():
 start(4,'The guide beside the deck','Each row shows an original card back, the folded size of one guide cover and an original face.')
 G=home.parents[1]/'illustrated/fold-02'
 for j,(t,k,deck) in enumerate([(112,'w015','cards'),(396,'l023','lots')]):
  record=next(r for r in manifest if not r['id'] and r['deck']==deck)
  src=repo/record['print'];assert sha256(src.read_bytes()).hexdigest()==record['print_sha256']
  m=Image.open(src).convert('RGB').crop((37,37,787,1087))
  picture(m,24,t,180,'Christmas',deck+' back');face(k,408,t)
  m=Image.open(G/f'side{1+j*2}.png').convert('RGB');assert m.size==(1368,972)
  picture(m.crop((0,0,342,486)),220.5,t+4.5,171,'folded',str(j))
  for x,w,s in zip(xs,[180,180,180],(['Word back','The first Chapter','Speak'] if not j else ['Lot back','Table reference','Jubilee'])):
   label(x,t+269,s)
 put(306,692,'Cards   2½ × 3½ in      •      Folded guides   2⅜ × 3⅜ in each      •      16 paper layers plus folds','I',12,navy,564,'center')
 end('This page compares size and style. Paper reading, one Chapter without coaching and box closure with both sheets and the full game still need a physical test.')
if __name__=='__main__':
 for f in (plate1,plate2,plate3,plate4):f()
 c.save()
 (home/'plate-index.json').write_text(json.dumps(dict(images=drawn,labels=labels),indent=1))
 print(pdf.name,pdf.stat().st_size,Counter(v[1] for v in drawn))
