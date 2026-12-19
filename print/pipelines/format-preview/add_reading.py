from pathlib import Path
def edit(path,*subs):
 p=Path(path)
 s=p.read_text()
 for a,b in subs:
  assert s.count(a)==1,(path,a)
  s=s.replace(a,b)
 p.write_text(s)
edit('site/index.html',('</head>','''<link rel="stylesheet" href="read.css">
<script defer src="read-data.js"></script>
<script defer src="read.js"></script>
</head>'''),
('<span class="mastTitle">Card comparison</span>','''<nav id="editions" aria-label="Comparison">
<button id="reading" aria-pressed="false">Large type</button>
<button id="prints" aria-pressed="false">Print history</button>
</nav>'''),
('    <section id="stage"', '''    <section id="comparison" aria-label="Large type comparison" hidden>
      <div id="versions" role="group" aria-label="View at full width">
        <button id="seePrint">Christmas card</button>
        <button id="seeAid">Reading aid</button>
      </div>
      <div id="sheets">
        <figure id="sourcePage"><figcaption>Christmas card</figcaption><div class="page"><img id="master" alt=""></div></figure>
        <figure id="aidPage"><figcaption>Large type · Reading aid</figcaption><div class="page">
          <article id="sheet" aria-live="polite">
            <div class="folio"><span id="part"></span><span id="rank"></span></div>
            <h2 id="word"></h2>
            <div class="bar"><span></span><b id="cost"></b><span></span></div>
            <div class="bodyText"><div id="copy"></div></div>
            <div id="scores"></div><div id="foot"></div>
          </article>
        </div></figure>
      </div>
      <div class="legend">Same 2½ × 3½ inch space. <span>The reading aid keeps the play text. The illustrated card keeps the study notes.</span></div>
    </section>
    <section id="stage"'''),
('<h2 id="noteTitle">What changed?</h2>', '''<h2 id="noteTitle">Two comparisons</h2>
  <p><strong>Large type</strong> pairs each Christmas card with a separate reading aid using the playtest rulebook. The aid shows what to do during play. Keep it beside the deck. On a phone, tap either label to switch.</p>
  <p><strong>Print history</strong> compares the same illustration before and after the border correction. Both backs are here too.</p>'''))
edit('site/library.js',("let current=byID.get(location.hash.slice(1))||picks[0]", """const hashID=()=>location.hash.replace(/^#(read-)?/,'');
let readingMode=!location.hash||location.hash.startsWith('#read-');
let current=byID.get(hashID())||byID.get('w003')"""),
(" if(location.hash!=='#'+c.id){\n   try{location.replace('#'+c.id)}catch{}\n }",''' if(isBack(c))readingMode=false;
 const dest='#'+(readingMode?'read-':'')+c.id;
 if(location.hash!==dest){try{location.replace(dest)}catch{}}'''),
(" if(id)choose(byID.get(id),true,id==='w002'?'fit':id==='w038'?'top':'text');"," if(id){readingMode=false;choose(byID.get(id),true,id==='w002'?'fit':id==='w038'?'top':'text')}"),
(" const c=byID.get(location.hash.slice(1));\n if(c&&c!==current)choose(c,true);", """ const c=byID.get(hashID()), read=location.hash.startsWith('#read-');
 if(c&&(c!==current||read!==readingMode)){readingMode=read;choose(c,true)}"""))
edit('site/viewer.js',('renderList();mode(sliding);choose(current);',"renderList();mode(sliding);"),(' const request=++seq;',''' const request=++seq;
 if(showReference(c)){pair.setAttribute('aria-busy','false');return}'''))
edit('check_files.py',("expected={'index.html',","expected={'read-data.js','read.js','read.css','index.html',"))
edit('verify.mjs',('h.view(1400,890)',"h.view(1400,890,'#w002')"))
edit('inspect.mjs',("await p.waitForFunction(()=>document.querySelectorAll('.frame img').length===2", "await p.waitForFunction(()=>document.body.classList.contains('reading') ? document.getElementById('master').naturalWidth>0 && !!document.getElementById('copy').innerText : document.querySelectorAll('.frame img').length===2"))

