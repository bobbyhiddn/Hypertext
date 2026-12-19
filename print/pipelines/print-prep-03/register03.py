"""Protect the common rule, with retained samples for comparison at trim resolution."""
from frame03 import *
def tracks():
 return [(AXIS-2,647,AXIS+3,SHOULDER+2),(AXIS-2,SHOULDER-2,TAB+3,SHOULDER+3),
  (TAB-2,SHOULDER-2,TAB+3,HEEL+3),(AXIS-2,HEEL-2,TAB+3,HEEL+3),
  (AXIS-2,HEEL-2,AXIS+3,1231),(TAB-1,CROSS-2,971,CROSS+3),(845,NOTES+2,847,NOTES+26)]
def locked():
 d=Image.new('L',(1024,1536))
 for i,(l,t,r,b)in enumerate(tracks()):
  extra=7 if i<6 else 5
  d.paste(255,(l-extra,t-extra,r+extra,b+extra))
 return d
@cache
def fixed():return locked()
def shade(bg,parts,levels):
 im=h.light(bg,parts,levels)
 im.paste(bg,(0,0),fixed())
 return im
def rail_id(native,trim):
 return [[c.pixels(native.crop(b)),c.pixels(trim.crop(c.trimbox(b)))]for b in tracks()]
