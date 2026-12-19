const fs = require('fs'),vm=require('vm'),assert=require('assert');
const s=fs.readFileSync(__dirname+'/../Hypertext-Reference.html','utf8');
const cards=Array.from(s.matchAll(/<article id="(.*?)">([\s\S]*?)<\/article>/g),m=>({id:m[1],textContent:m[2].replace(/<[^>]+>/g,'').replaceAll("&#x27;", "'").replaceAll("&nbsp;", " ")}));
const sections=['lot','word'].map(k=>({querySelector(){return cards.find(c=>c.id.startsWith(k) && !c.hidden)}}));
const q={value:'', addEventListener(event,handler){this.onChange=handler}}, count={};
const doc={getElementById(id){return id==='q'?q:count},querySelectorAll(x){return x==='article'?cards:x.startsWith('section')?sections:[]}};
vm.runInNewContext(s.match(/<script>([\s\S]+?)<\/script>/)[1],{document:doc});
function query(t){q.value=t;q.onChange();return cards.filter(a=>!a.hidden).map(a=>a.id)}
assert.strictEqual(query('').length,120);assert.deepStrictEqual(query('#001'),['word-001']);
assert.ok(query('Grace').includes('word-001'));assert.deepStrictEqual(query('Lot 27'),['lot-27']);
assert.deepStrictEqual(query('2/3 letters'),['lot-27','lot-28','lot-29','lot-30']);
assert.deepStrictEqual(query('missing012345'),[]);assert.ok(sections.every(a=>a.hidden));
assert.strictEqual(query('  ').length,120);assert.ok(sections.every(a=>!a.hidden));
console.log('PASS: 120 entries, number, Word, Lot, split rewards, no results and clearing the filter.');
