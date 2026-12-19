from pathlib import Path
here=Path(__file__).resolve().parent
for name in ['design','panels','learn','table']:
 src=here/(name+'.py')
 exec(compile(src.read_bytes(),str(src),'exec'))
draw([learn,tryit,play,lookup])
