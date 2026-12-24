'use strict';
const fs = require('node:fs'), path = require('node:path');
const {execFileSync} = require('node:child_process');
const {pathToFileURL} = require('node:url');
const assert = require('node:assert/strict');
const {chromium} = require('playwright');
const windowed=process.argv.includes('--window');
if (windowed) {
  assert.equal(process.env.WAYLAND_DISPLAY,'pw-check');
  assert(process.env.XDG_RUNTIME_DIR.startsWith(__dirname+'/v.'));
}
const root = '/home/cap/deliveries/hypertext/towerfall-20261219/Hypertext-Towerfall';
const inventory = JSON.parse(execFileSync('python3',['-c',`
from pathlib import Path
import csv, json, struct, re, sys
root=Path(sys.argv[1])
assert root.resolve()==root
files={}
with (root/'Inventory.csv').open(newline='',encoding='utf-8-sig') as source:
    rows=csv.reader(source)
    next(rows)
    for row in rows:
        for i in (4,5):
            key=row[i]
            if not key: continue
            p=root/key
            assert p.resolve()==p and p.is_relative_to(root/'Upload') and p.suffix=='.png'
            digest=row[i+3].strip().lower()
            assert re.fullmatch('[0-9a-f]{64}',digest)
            if key in files:
                assert files[key]['digest']==digest
                continue
            with p.open('rb') as f: header=f.read(24)
            width, height=struct.unpack('>II',header[16:24])
            files[key]=dict(file=str(p),name=p.name,width=width,height=height,digest=digest)
assert len(files)==222 and set(files)=={str(p.relative_to(root)) for p in (root/'Upload').rglob('*.png')}
print(json.dumps(list(files.values())))
`,root],{encoding:'utf8'}));
const batches = [];
for(const f of inventory) {
  const last = batches.at(-1);
  if(!last || last.length===25 || path.dirname(f.file)!==path.dirname(last[0].file)) batches.push([]);
  batches.at(-1).push(f);
}
const local=pathToFileURL(path.join(__dirname,'picker.html')).href;
async function test(kind,opts) {
  const browser = await chromium.launch({headless:!windowed,args:windowed?['--ozone-platform=wayland']:[], chromiumSandbox:true,timeout:10000,...opts});
  try {
    const p = await browser.newPage({offline:true,serviceWorkers:'block'});
    p.setDefaultTimeout(12000);
    const other=[];
    await p.route('**/*',r=>{
      if(r.request().url()===local) return r.continue();
      other.push(r.request().resourceType());return r.abort();
    });
    await p.goto(local);
    assert.equal(await p.evaluate(()=>window.isSecureContext && !!crypto.subtle),true);
    let verified=0;
    for(const batch of batches){
      const [picker]=await Promise.all([p.waitForEvent('filechooser'),p.getByText('Select print files').click()]);
      assert(picker.isMultiple());
      await picker.setFiles(batch.map(f=>f.file));
      const result=await p.locator('input').evaluate(async input=>{
        const checks=[];
        for(const f of input.files){
          const bytes = await f.arrayBuffer();
          const digest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),v=>v.toString(16).padStart(2,'0')).join('');
          const img = await createImageBitmap(f);
          checks.push({name:f.name,width:img.width,height:img.height,digest});
          img.close();
        }
        return checks;
      });
      assert.equal(result.length,batch.length);
      result.forEach((obj,i)=>{
        const {file,...expected}=batch[i];
        for(const k of Object.keys(expected)) if(obj[k]!==expected[k]) throw Error(expected.name+' '+k+' mismatch');
      });
      verified += result.length;
    }
    assert.equal(await p.evaluate(()=>window.changes),batches.length);
    assert.equal(other.length,0);
    assert.equal(verified,222);
    return {kind,browser:browser.version(),verified,batches:batches.length,offPageRequests:other.length};
  } finally {await browser.close()}
}
(async()=>{
  const results = {mode:windowed?'virtual Wayland':'headless',time:new Date().toISOString(), playwright:require('playwright/package.json').version, tests:[]};
  const installed = execFileSync('which',['chromium'],{encoding:'utf8'}).trim();
  for(const [kind,opts] of [['installed',{executablePath:installed}],['playwright',{channel:'chromium'}],['playwright-shell',{}]]) {
    if (windowed && kind==='playwright-shell') continue;
    try {const result=await test(kind,opts);console.log(result);results.tests.push(result)}
    catch(e){console.error(kind,e.message.slice(0,800));process.exitCode=1}
  }
  if(!process.exitCode) fs.writeFileSync(path.join(__dirname,windowed?'verified-window.json':'verified.json'),JSON.stringify(results,null,2)+'\n');
})();

