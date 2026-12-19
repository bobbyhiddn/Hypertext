"""Offline measurement on captured Christmas rasters. No image mutation."""
from pathlib import Path
import sys
here=Path(__file__).resolve().parent
ref=here.with_name('whole-face-01')
sys.path.insert(0,str(ref))
from junctions import *
import hashlib
def read(p):return json.loads(p.read_text())
def save(p,v):p.write_text(json.dumps(v,ensure_ascii=False,sort_keys=True,indent=1,allow_nan=False)+'\n')
def hashfile(p):return hashlib.sha256(p.read_bytes()).hexdigest()
edition=read(ref/'review/operator_review/ppaug-046-offline/edition.json')['cards']
prior16=read(ref/'unresolved.json')
fixed90=read(ref/'fixed-pips.json')
prior30=read(ref/'lots.json')
def source(k):
 s=ref/'review'/edition[k]['source']
 assert hashfile(s)==edition[k]['source_sha256']==cards[k]['source_sha256']
 return Image.open(s).convert('RGB')
