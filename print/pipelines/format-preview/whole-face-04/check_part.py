"""Shard and save each negative result as it finishes, under a new folder."""
from refusals import *
root = here/"requests"
index=sr.load(root/"index.json")["requests"]
i = int(sys.argv[1])
assert i in range(3)
keys=[r["tag"] for r in index][i::3]
assert len(keys)==80
store=here/("rejections-%d"%i)
store.mkdir(exist_ok=True)
for tag in keys:
    dest=store/(tag+".json")
    if dest.exists():
        data=sr.load(dest)
        assert data and all(r["tag"]==tag for r in data)
        continue
    with tempfile.TemporaryDirectory(dir=here/"tmp") as tmp:
        failures=check(root,tag,Path(tmp),extended=tag in {"w003-15","l019-15"})
    sr.write(dest,sr.json_text(failures))
results=[r for t in keys for r in sr.load(store/(t+".json"))]
print(i,len(keys),len(results),Counter(r["rejection"] for r in results))
