from pathlib import Path
def patch(file,edits):
    p=Path(file);s=p.read_text()
    for a,b in edits:
        if a not in s:raise ValueError(a)
        s=s.replace(a,b)
    p.write_text(s)
patch('word.py',[
('from copy import deepcopy','from stone import stone,stone_plan,stone_positions,stone_verse'),
('    return p\n','    return stone_plan(p,k,g,v) if k=="w008" else p\n'),
('    if v!=\'C\':','    if k=="w008":return stone_positions(h,words,g,p,v)\n    if v!=\'C\':'),
('def fix_scatter(im,out,dy):','def bottom_clearance(k,im,out,dy):\n    touch=(141,341) if k=="w004" else (417,607)'),
('for x in (141,341):','for x in touch:'),
("    if k=='w004' and v=='B':","    if k=='w008':ops+=stone_verse(im,out,maps[0].index(837)-837,c,margin)\n    elif k=='w004' and v=='B':"),
("    if k=='w004':fix_scatter(im,out,maps[0].index(1399)-1399)","    if k in ('w004','w008'):bottom_clearance(k,im,out,maps[0].index(1399)-1399)"),
("[88,1287,963,1431 if k=='w004' else 1425]","[88,1284,963,1431 if k in ('w004','w008') else 1425]"),
("seam,r-14,1185","seam,r-14,1189 if k=='w008' else 1185"),
("widths=[","widths=[")])
patch('lot.py',[
("""        piece=im.crop((245,556,791,660))
        out.paste(piece,(245+dx,556))
        q=im.crop((791,556,933,660))
        out.paste(q.transpose(Image.Transpose.FLIP_LEFT_RIGHT),(791+dx,556))""",
"""        # Feather through real, unlettered parchment around both lines.
        paper=im.crop((796,553,936,666)).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        patch=paper.resize((216,113),Image.Resampling.BICUBIC)
        matte=Image.new('L',patch.size)
        matte.paste(255,(13,5,199,106))
        out.paste(patch,(602,553),matte.filter(ImageFilter.GaussianBlur(3.5)))
        piece=im.crop((219,552,812,666))
        stencil=Image.new('L',piece.size)
        stencil.paste(255,(23,7,570,106))
        soft=stencil.filter(ImageFilter.GaussianBlur(4.0))
        solid=piece.getchannel('R').point(lambda q:255 if q<170 else 0)
        out.paste(piece,(219+dx,552),ImageChops.lighter(soft,solid))"""),
("        require(pixels(im.crop(src))==pixels(out.crop(dest)))",
"""        srcink=im.crop(src)
        eye=srcink.getchannel('R').point(lambda z:255 if z<150 else 0)
        require(ImageChops.multiply(ImageChops.difference(srcink,out.crop(dest)).convert('L'),eye).getbbox() is None,'verse')"""),
("        out.paste(im.crop((44,1092,988,1210)),(44,1092-lift))",
"""        topbar=im.crop((44,1092,988,1210))
        matte=Image.new('L',topbar.size,255)
        for j in range(12):matte.paste(j*22,(0,j,944,j+1))
        out.paste(topbar,(44,1092-lift),matte)""")])

