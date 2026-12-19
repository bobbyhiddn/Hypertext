import json,pathlib,collections
F=pathlib.Path('/home/cap/deliveries/hypertext/print-prep-03/run01')
for n in (1,5,6,18,32,81,90):
 z=json.loads((F/f'checks/w{n:03}.json').read_text());print(n,[a for a in z['spacing'] if a[0]=='native']);print([(f['group'],f['text'],f['dst'][2]-f['dst'][0],f['dst'][3]-f['dst'][1])for f in z['fields']if f['group']>=4])
print('shape',collections.Counter(tuple(sum(f['group']==i for f in json.loads(p.read_text())['fields'])for i in (4,5))for p in (F/'checks').glob('w0[0-9][0-9].json') if p.stem!='w000'))
