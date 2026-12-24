"""Read the September review and the controlled evidence. Never rewrite an approved baseline."""
import argparse, csv, hashlib, html, io, json, re, subprocess as sp, sys
from collections import defaultdict,Counter
from pathlib import Path

D=Path(__file__).resolve().parent
K=D.parents[2]
G=Path('/home/cap/Code/Hypertext-Game')
O=K.parent/'format-preview/original-type/checks'
S=K/'checks/september'
def need(condition,why):
    if not condition:
        raise ValueError('Review needed — '+why)

def lines(name):
    return (D/name).read_text().splitlines()
def read_csv(path):
    with path.open(newline='',encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))
def clock(t):
    return '%02d:%02d'%divmod(t,60)

def seconds():
    out=[]
    for minute,row in enumerate(lines('../timecodes.txt')):
        need(re.fullmatch(r'(?:[0-5][0-9])+',row),'malformed seconds')
        out.extend(minute*60+int(v) for v in re.findall('..',row))
    need(len(out)==2117 and out==sorted(out) and out[0]==6 and out[-1]==3765
         and len(set(out))==1462,'source order or length')
    return out

def check_source(source,times):
    # Read the exact pasted message on stdin. Never echo or save the personal text.
    body=source.removesuffix('\n')
    need(hashlib.sha256(body.encode()).hexdigest() == lines('source.sha256')[0],'paste has changed')
    parts=re.split(r'(?m)^\[EN>EN\] \[(\d\d):(\d\d):(\d\d)\]\n',body)
    found=[]
    for i in range(1,len(parts),4):
        h,m,s,pair=parts[i:i+4]
        pair=pair.split('</pasted-text>')[0].strip('\n').splitlines()
        need(len(pair)==2 and pair[0]==pair[1],'different echo at entry '+str(len(found)+1))
        found.append(int(h)*3600+int(m)*60+int(s))
    need(times==found,'source entries')
    print('Matched original paste, all echo pairs and all positions, including shared timestamps.')

# Every ID names the same finding in the original report and the first folding review.
def tags(raw,allowed):
    if raw=='-':
        return []
    nums=[int(v) for v in raw.split(',')]
    need(set(nums)<=allowed and len(nums)==len(set(nums)),'invalid or repeated finding '+raw)
    return nums

def build_ranges(source,times):
    spans=[]
    cursor=1
    for row in source:
        bounds,ids,note=row.split(' ',2)
        a,b=map(int,bounds.split('-'))
        need(a==cursor and a<=b<=len(times) and note.strip(),'missing or overlapping position '+str(cursor))
        cursor=b+1
        nums=tags(ids,set(range(1,30))-{5})
        spans.append((a,b,nums,note))
    need(cursor==len(times)+1,'unaccounted end of transcript')
    # Separate reversals, easily overlooked material and the closing discussion.
    for n,ref in [(42,6),(220,11),(478,23),(545,23),(665,19),(674,19),(1076,8),(1138,20),
                  (1388,22),(1439,22),(1622,8),(1831,21),(1870,12),(1896,6),(1920,28),
                  (1927,7),(1976,26),(1985,27),(2013,29),(2064,29),(2072,28),(2088,28),(2107,29)]:
        need(any(a<=n<=b and ref in ids for a,b,ids,_ in spans),'lost link at '+str(n))
    return spans

def reports(spans,times):
    base=[s for s in (K/'Playtest-review.md').read_text().splitlines() if re.match(r'^\| (\d|Dec)',s)]
    panels=read_csv(O/'fold-01-review.csv')
    tasks=[s.split('|') for s in lines('actions.txt')]
    need(len(base)==len(panels)==len(tasks)==29,'review or action count')
    by_id=defaultdict(list)
    periods=[['Start entry','End entry','From','Through','Finding IDs','Review cue']]
    for a,b,nums,note in spans:
        periods.append([a,b,clock(times[a-1]),clock(times[b-1]),' '.join('F%02d'%n for n in nums) or 'Context',note])
        for num in nums:
            by_id[num].append((a,b))
    findings=[['ID','Area','Player observation or request','Original citations','Source entries or follow-up',
               'Decision and limits','Evidence','First folding proof panels','Next check']]
    for n,(line,p,task) in enumerate(zip(base,panels,tasks),1):
        key,area,proof,action=task
        _,cited,obs,decision,_=map(str.strip,line.split('|'))
        need(key==p['item']==str(n) and p['time']==cited and p['observation']==obs,'crosswalk F%d'%n)
        need(all(v.strip() for v in [area,action,decision,obs,proof]),'missing action F%d'%n)
        ranges=by_id[n]
        if n==5:
            need(not ranges and cited.startswith('Dec'),'later request attributed to September')
            ref='12 December • original lettering follow-up'
        else:
            need(ranges and re.findall(r'\d+:\d\d',cited),'missing evidence F%d'%n)
            for stamp in re.findall(r'\d+:\d\d',cited):
                need(any(stamp in map(clock,times[a-1:b]) for a,b in ranges),'unlinked '+stamp+' in F%d'%n)
            ref=', '.join('%d–%d'%ab for ab in ranges)
        findings.append(['F%02d'%n,area,obs,cited,ref,decision.replace('**',''),proof,
                         p['relevant panels'] or 'Physical proof',action])
    return findings,periods

def compare():
    rows=read_csv(S/'trials-table-50.csv')
    expected={('kit','heuristic'):246,('single','heuristic'):81,('wreath','heuristic'):245,
              ('kit','random'):245,('single','random'):245,('wreath','random'):244}
    counts=Counter()
    deals=defaultdict(dict)
    for r in rows:
        mode,policy=r['mode'],r['policy']
        key=policy,int(r['seats']),int(r['seed'])
        need((mode,policy) in expected and mode not in deals[key] and r['status'] in ('done','limit'),'trial')
        deals[key][mode]=r['deal']
        counts[mode,policy]+=r['status']=='done'
    need(set(deals)=={(p,n,i) for p in ('random','heuristic') for n in range(2,7)
                      for i in range(1,51)},'missing starting deal')
    need(counts==expected and all(len(v)==3 and len(set(v.values()))==1 for v in deals.values()),
         'outcome changed or deals do not match')
    print('Matched all 1,500 trials across the same 500 starts, including time limits.')
    rows=read_csv(O/'fit.csv')
    cards={f'{prefix}{n:03d}' for prefix,end in [('l',30),('w',90)] for n in range(1,end+1)}
    fit={}
    for row in rows:
        key=row['card'],row['percent']
        need(fit.setdefault(key,row['result'])==row['result'],'inconsistent component result')
        need(abs(float(row['target_px'])-float(row['source_px'])*(1+int(row['percent'])/100))<0.011,
             'original scale '+str(key))
    need(set(fit)=={(c,p) for c in cards for p in ('15','20')},'fit study coverage')
    exceptions={r['id']:r for r in read_csv(O/'exceptions.csv')}
    need(set(exceptions)=={c for (c,_),result in fit.items() if result!='clear'},'missing exceptions')
    for pct,total in [('15',68),('20',63)]:
        need(sum(fit[c,pct]=='clear' for c in cards)==total,'fit study '+pct)
        need(all(fit[c,pct]==r[pct+'%'] for c,r in exceptions.items()),'exception status')
    ref=K/'Hypertext-Reference.html'
    book=json.loads((O/'reference-match.json').read_text())
    text=' '.join(html.unescape(re.sub('<[^>]*>','',ref.read_text())).split())
    need(hashlib.sha256(ref.read_bytes()).hexdigest()==book['reference'] and
         len(book['abilities'])==90 and len(book['lots'])==30 and all(
         ' '.join(a.split()) in text for a in book['abilities'].values()),'printed ability reference')
    print('Matched reference text and first fit study. 52 at +15% and 57 at +20% still need layout review.')

def output(name,rows,export):
    b=io.StringIO(newline='')
    csv.writer(b).writerows(rows)
    data=b.getvalue().encode('utf-8-sig')
    path=D/name
    if export:
        path.write_bytes(data)
    need(path.read_bytes()==data,'outdated '+name)

def must_fail(fn,*args):
    try:
        fn(*args)
    except ValueError:
        return
    raise ValueError('deliberately damaged fixture was accepted')

def main():
    opts=argparse.ArgumentParser()
    opts.add_argument('--source',action='store_true')
    opts.add_argument('--export',action='store_true')
    args=opts.parse_args()
    sp.run(['sha256sum','--quiet','-c','inputs.sha256'],cwd=D,check=True)
    sp.run([sys.executable,'-I',D.parent/'verify.py'],check=True)
    sp.run(['lua5.1',D/'late.lua'],cwd=G,check=True)
    times=seconds()
    if args.source:
        raw=sys.stdin.read()
        check_source(raw,times)
        must_fail(check_source,raw.replace('six cards to play anything','five cards to play anything',1),times)
    else:
        print('Archived index only. No new comparison with private text in this run.')
    source=lines('spans.txt')
    spans=build_ranges(source,times)
    must_fail(build_ranges,source[:10]+source[11:],times)
    must_fail(build_ranges,[source[0]]+source,times)
    must_fail(build_ranges,[row.replace('1927-1936 7,','1927-1936 14,') for row in source],times)
    must_fail(build_ranges,source[:-1],times)
    findings,periods=reports(spans,times)
    summary=[['Generated summary topic','Finding IDs','Disposition']]
    for row in lines('summary.txt'):
        k,ids,reason=row.split('|')
        nums=tags(ids,set(range(1,30)))
        need(k and reason and (nums or k=='Other conversation'),'unlinked summary topic')
        summary.append([k,' '.join('F%02d'%n for n in nums) or 'Context',reason])
    need(len(summary)==16 and [r[0][:8] for r in summary[-4:]]==['Action '+str(i) for i in range(1,5)],'actions')
    compare()
    output('Hypertext-Findings.csv',findings,args.export)
    output('Source-index.csv',periods,args.export)
    output('Summary-check.csv',summary,args.export)
    print('Verified',len(times),'entries in',len(spans),'review spans, 28 September findings plus the December request.')
    print('Human reading, play, box fit and the digital tiebreak remain unverified or open.')
if __name__=='__main__':
    main()
