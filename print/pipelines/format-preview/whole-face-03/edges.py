"""Do not count fictitious white margins outside the contact rectangle.
The full width of every measured word remains the floor. The reservations
extend past the original ends only where they would actually reach them.
"""
from refinements import *
from functools import reduce
from operator import or_

@cache
def boundary(k,d):
    out=[]
    for (old,mask),(width,rows) in zip(inputs(k)[0],localized(k,d),strict=True):
        if width==old:out.append((old,dict(mask)));continue
        union=reduce(or_,rows.values())
        l=min(d,(union&-union).bit_length()-1)
        r=max(d+old,union.bit_length())
        assert 0<=l<=d<=r<=old+2*d
        trimmed={y:row>>l for y,row in rows.items()}
        assert r-l>=old
        assert all((row>>l)<<l==row and row.bit_length()<=r for row in rows.values())
        assert all((trimmed[y] & (bits<<(d-l)))==bits<<(d-l) for y,bits in mask.items())
        out.append((r-l,trimmed))
    return out

if __name__=='__main__':
    result={}
    for k in ('w006','w023'):
        result[k]=[]
        for d in (1,2):
            for minw in (415,510):
                z=choose(k,15,d,counts=(4,),method=boundary,spacing=(8,7,9,6,10,5),minwidth=minw)
                print(k,d,minw,z['options'],z['choice']['spare'],z['choice']['gaps'],z['choice']['steps'],z['choice']['text'])
                result[k].append(z)
    for d in (0,1,2):
        print(three('w006',d,boundary))
    save(OUT/'boundary.json',result)
