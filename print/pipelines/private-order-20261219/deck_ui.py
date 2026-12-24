"""Read a single editor slot using the saved component ID, field label and card name."""
from session_ui import *
from ledger import current,export,log
from verify import capture
import ctypes,select,struct
def in_editor(apps,row):
 d,w=visible(apps)
 if ORIGIN+page(d)!=row['editor_path']:raise RuntimeError('wrong editor')
 if not state(w,1):raise RuntimeError('Firefox must be the active window')
 if list(pickers(apps)):raise RuntimeError('file chooser already open')
 return d
def locate(d,row):
 assert ORIGIN+page(d)==row['editor_path']
 assert row['part'] in ('Words','Lots')
 count={'Words':90,'Lots':30}[row['part']]
 edit=editor(d)
 assert ('All %s cards from the deck will be printed with the game.'%count)==text(at(edit,'.4.3.1.1'))
 assert text(at(edit,'.4.3.3.1'))=='1'
 if row['field']=='Face':
  index=int(row['slot'][1:])
  assert 1<=index<=count
  card=at(edit,'.4.4.'+str(index+1))
  assert role(at(card,'3.1'))=='entry' and text(at(card,'3.1'))==row['editor_name']
  assert text(at(card,'4.1'))=='1' and menuval(at(card,'5.1'))=='Deck'
  widget=at(card,'6')
 else:
  assert row['field']=='Back' and text(at(edit,'4.3.0.1'))==row['editor_name']
  widget=at(edit,'4.3.2.0')
 assert name(at(widget,'0'))==row['field']
 assert row['dimensions'] in text(at(widget,'1.0'))
 assert actions(at(widget,'1'))==['click']
 return widget
def download_button(widget):
 links=[t for _,r,n,t in walk(widget) if r=='button' and n=='Download']
 assert len(links)==1 and actions(links[0])==['press']
 return links[0]
@contextlib.contextmanager
def download_event():
 # Listen only for new images completed during this individual button press.
 downloads=Path('/home/cap/Downloads')
 assert downloads.resolve()==downloads and downloads.is_dir()
 libc=ctypes.CDLL(None,use_errno=True)
 fd=libc.inotify_init1(os.O_NONBLOCK|os.O_CLOEXEC)
 if fd<0:raise OSError(ctypes.get_errno())
 try:
  wd=libc.inotify_add_watch(fd,os.fsencode(downloads),0x8|0x80)
  if wd<0:raise OSError(ctypes.get_errno())
  def watch(timeout=20):
   start=time.monotonic(); found=set(); last=None
   while time.monotonic()-start<timeout:
    if select.select([fd],[],[],0.25)[0]:
     data=os.read(fd,32768)
     offset=0
     while offset<len(data):
      _,mask,_,size=struct.unpack_from('iIII',data,offset)
      offset+=16
      leaf=os.fsdecode(data[offset:offset+size].split(b'\0')[0])
      offset+=size
      p=downloads/leaf
      if p.parent==downloads and p.suffix.lower() in ('.png','.jpg','.jpeg','.webp') and p.is_file() and p.stat().st_size>0:
       found.add(p)
       last=time.monotonic()
    if found and last and time.monotonic()-last>0.9:break
   if len(found)!=1:raise RuntimeError('completed image count %d. Inspect target UI before retry.'%len(found))
   return next(iter(found))
  yield watch
 finally:os.close(fd)
def save_from_editor(apps,data,key,phase='original'):
 row=data[key]
 assert row['part'] in ('Words','Lots')
 if phase=='original' and row['saved_sha256']:raise RuntimeError('already captured')
 d=in_editor(apps,row)
 widget=locate(d,row)
 button=download_button(widget)
 with download_event() as completed:
  assert page(d) and not locked() and name(button)=='Download'
  activate(button)
  p=completed()
 assert ORIGIN+page(d)==row['editor_path']
 return capture(data,key,p,ORIGIN+page(d),phase)
