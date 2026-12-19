const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const root="Parchment/"
const html=fs.readFileSync(root+'START-HERE.html','utf8')
const el=Object.fromEntries(Array.from(html.matchAll(/ id="([^"]+)"/g),v=>[v[1],{
 setAttribute(k,v){this[k]=v},classList:{toggle(k,v){this[k]=v}}
}]))
const go=html.split('<script>')[1].split('</script>')[0]
vm.runInNewContext(go,{document:{getElementById(id){assert.ok(el[id]);return el[id]}}})
assert.equal(el.which.selectedIndex,2)
assert.match(el.frame.src,/003-Mighty/)
const faces=new Set(),backs=new Set()
for(let i=0;i<120;i++){
 el.which.selectedIndex=i
 el.which.onchange()
 const p=el.frame.src
 const words=i<90
 const id=String((i%90)+1).padStart(3,'0')
 assert.ok(p.includes((words?'Word-':'Lot-')+id+'-')&&fs.existsSync(root+p))
 assert.equal(el.full.href,p)
 faces.add(p)
 el.flip.onclick()
 assert.equal(el.frame.src,words?'Upload/Words/Parchment-Word-Back.png':'Upload/Lots/Parchment-Lot-Back.png')
 assert.equal(el.frame.src,el.full.href)
 assert.ok(fs.existsSync(root+el.full.href))
 backs.add(el.full.href)
 el.flip.onclick()
 assert.equal(el.frame.src,p)
}
el.next.onclick();assert.equal(el.which.selectedIndex,0)
el.prev.onclick();assert.equal(el.which.selectedIndex,119)
el.marks.onclick();assert.equal(el.stage.classList.guides,true)
el.marks.onclick();assert.equal(el.stage.classList.guides,false)
assert.equal(faces.size,120);assert.equal(backs.size,2)
console.log('Verified selection, navigation, guides, original links and every back mapping')
