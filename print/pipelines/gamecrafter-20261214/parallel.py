from pathlib import Path
s=Path('plans.py').read_text()
start=s.index('    if i==1:')
end=s.index('    if i==2:',start)
new="""    if i==1:
        # Full-width play, parallel readings, parallel original-language notes.
        # These rules stay put for every Word. Adjust inner padding only.
        A(644,821);h(826)
        box(1,832,1022,'head',63,504)
        box(2,832,1022,'head',516,969)
        v(510,832,1022);h(1028);L(1034,1225)
"""
Path('plans.py').write_text(s[:start]+new+s[end:])
