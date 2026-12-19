from pathlib import Path
p=Path('frame.py')
s=p.read_text()
a=s.index('    blank=img.copy()')
s=s[:a]+'''    # Remove sharpening halos left near displaced letters. Extend the
    # transition only through adjacent blank paper, never through the bevel.
    soft=band.filter(ImageFilter.GaussianBlur(3.6))
    matte=stencil.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(2.4))
    band=Image.composite(soft,band,matte)
    blank=img.copy()
'''+s[s.index('    blank.paste',a):]
a=s.index('    # Feather')
s=s[:a]+'''    # Carry each complete corner and junction with its horizontal rule.
    # At these columns the only removable space is mid-rail. The two
    # language columns rejoin at the *same* y before each junction.
    for tag,l,r,mid in [('OT',43,80,847),('OT',956,993,847),
          ('NT',43,80,979),('NT',956,993,979),
          ('languages',43,89,1130),('languages',494,543,1130),
          ('languages',944,993,1130)]:
        oldmap=row_map(cuts,need,l<519)
        alt=[];drop=0
        for t,a,b,cols in cuts:
            if t!=tag:alt.append([t,a,b,cols]);continue
            if t=='languages' and cols[0][0]>497:continue
            drop+=b-a
        lo=mid-drop//2
        alt.append(['straight',lo,lo+drop,[]])
        newmap=row_map(alt,need,l<519)
        start=next((i for i,(a,b) in enumerate(zip(oldmap,newmap)) if a!=b),None)
        if start is None:continue
        stop=max(i for i,(a,b) in enumerate(zip(oldmap,newmap)) if a!=b)+1
        for i in range(start,stop):
            y=newmap[i]
            out.paste(img.crop((l,y,r,y+1)),(l,i))
        trace.append((tag,l,r,lo,drop,start,stop))
    # Feather'''+s[a+len('    # Feather'):]
p.write_text(s)
p=Path('build.py')
s=p.read_text().replace("        x=518-width/2","        if k=='w004' and j in (1,2):base-=1.25\n        x=518-width/2")
p.write_text(s)

