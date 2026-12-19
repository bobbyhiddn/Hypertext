"""Compare editor image downloads saved explicitly for one slot by Chromium.

The caller must identify the private game, component and field through the UI.
Use incoming() for the download.saveAs path. Only record() writes evidence.
Never use a downloaded image as an upload source.
"""
import hashlib, io, os, re, secrets
from pathlib import Path
from PIL import Image
import ledger
from verify import compare

BASE = ledger.HERE
GAME = ledger.ORIGIN + ledger.ROOT
INBOX = BASE / 'chromium-images'
MATCHES = ('identical pixels', 'identical file')
TYPES = {'Words':'PokerDeck','Lots':'PokerDeck','Tarot':'TarotFolio',
         'Letters':'MediumCircleChit','Box':'SmallStoutBox',
         'Insert':'SmallStoutTarotInsert','Rings':'BullseyeChit'}
EXT = {'PNG':'.png','JPEG':'.jpg','WEBP':'.webp'}
def require(cond, reason):
    if not cond:
        raise ValueError(reason)
def location(data, slot, url, name, field, phase):
    require(phase in ('original','reopened'), 'unknown phase')
    require(slot in data, 'unknown placement')
    row = data[slot]
    require(row['slot'] == slot and row['field'] == field, 'wrong field')
    prefix = GAME + '/' + TYPES[row['part']] + '/'
    require(url.startswith(prefix) and re.fullmatch(
        '[0-9a-fA-F]{8}-(?:[0-9a-fA-F]{4}-){3}[0-9a-fA-F]{12}', url[len(prefix):]),
        'wrong component route')
    require(url == row['editor_path'] and name and name == row['editor_name'],
            'identify this component and name in the editor first')
    require(phase != 'original' or not row['saved_sha256'], 'already captured')
    return row
def incoming(data, slot, url, name, field, phase):
    location(data, slot, url, name, field, phase)
    INBOX.mkdir(mode=0o700, exist_ok=True)
    require(INBOX.resolve()==INBOX and INBOX.is_dir(), 'wrong download folder')
    return INBOX / (slot+'-'+phase+'-'+secrets.token_hex(12)+'.image')
def check(data, slot, url, name, field, phase, path):
    row = location(data, slot, url, name, field, phase)
    p = Path(path)
    require(p.parent==INBOX and re.fullmatch(re.escape(slot+'-'+phase+'-')+
        r'[0-9a-f]{24}\.image',p.name), 'wrong slot, phase or download folder')
    require(p.resolve()==p and p.is_file() and 0<p.stat().st_size<75000000,
            'invalid image file')
    blob = p.read_bytes()
    with Image.open(io.BytesIO(blob)) as im:
        require(im.format in EXT and im.width*im.height <= 18000000 and
                getattr(im,'n_frames',1)==1, 'unexpected download')
        ext=EXT[im.format]
        im.verify()
    with Image.open(io.BytesIO(blob)) as im:
        im.load()
    digest = hashlib.sha256(blob).hexdigest()
    result = compare(row,blob)
    return blob, ext, digest, result
def record(data, slot, url, name, field, phase, path):
    blob, ext, digest, result = check(data,slot,url,name,field,phase,path)
    directory = BASE / phase
    directory.mkdir(mode=0o700,exist_ok=True)
    require(directory.resolve()==directory, 'wrong evidence directory')
    copy = directory / (slot+'-'+digest[:16]+ext)
    require(not copy.is_symlink(), 'unexpected link')
    if not copy.exists():
        with copy.open('xb') as f:
            f.write(blob)
            f.flush()
            os.fsync(f.fileno())
    require(copy.read_bytes()==blob,'evidence copy mismatch')
    event = dict(status=phase+' '+result,evidence=str(copy.relative_to(BASE)),
                 saved_sha256=digest,source=url,field=field,editor_name=name)
    ledger.log(slot,**event)
    data[slot].update({k:v for k,v in event.items() if k in data[slot]})
    return result
def upload_source(data, slot, url, name, field, *, confirmed_blank=False):
    row = location(data,slot,url,name,field,'reopened')
    if confirmed_blank:
        require(row['part'] not in ('Words','Lots') and not row['saved_sha256'] and
                row['status'] in ('blank at inventory','component absent at inventory',
                                  'blank in editor'), 'recheck occupied or pending slot')
    else:
        require(row['status'] in ('original different pixels','original different dimensions',
             'original same pixels, inspect color profile'), 'match, unbacked or pending image')
        original = BASE / row['evidence']
        require(original.parent==BASE/'original' and original==original.resolve() and
                original.name.startswith(slot+'-') and
                ledger.sha(original)==row['saved_sha256'], 'original missing or changed')
    source=ledger.KIT/row['expected']
    require(source.resolve()==source and source.is_relative_to(ledger.KIT/'Upload')
            and source.suffix=='.png' and ledger.sha(source)==row['digest'],
            'check the source file')
    return source
