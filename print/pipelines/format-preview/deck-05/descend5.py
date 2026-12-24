"""Use the whole RE already present on RIGHTEOUS. Same aspect, full color, all samples.
Project it into DESCEND's original registration before applying either comparison gain.
"""
from match_grid5 import grid5,source5a,reference5
from register5 import *
def align5(k,cc,parts,targets,skip,proof,evidence):
 from borrowed5 import tones5
 require(k=='w011' and targets==[31] and not skip)
 target,upper=reference5()
 require(set(cc[31][1])==target)
 pair,cl=source5a('w028')
 require(wordcopy('w028')['ABILITY_TEXT'].split()[24]=='LORE'==disputed[k]['tokens'][16])
 require([b for b,p,f in cl]==[(719,716,734,738),(735,715,755,738),(756,716,790,738)])
 require([cc[i][0] for i,x,y in parts[16]]==[(291,717,307,739),(308,717,329,740)])
 scale=1.05;x=330.375;y=717.5
 native,q,rgba=grid5(cl,2,scale,x,y);raw,ink,f=cl[2]
 require(native==(330,717,366,741) and len(q)==492 and len(ink)==387)
 # Check every source sample survived in at least one location, not just the palette.
 inv=lambda u,v:(raw[0]+int((8*u+4-2643)*20//168),raw[1]+((v-717)*20//21))
 require({inv(*p) for p in q}==set(ink))
 require({inv(*p):color for p,color in rgba.items()}==f)
 require(all(p in rgba for p in q))
 require(set(q).isdisjoint({a for i,_,_ in parts[16] for a in cc[i][1]}))
 source5colors=tones5('w028',ink);contact5colors=tones5(k,target)
 delta=[max(abs(i-j) for i,j in zip(a,b)) for a,b in zip(source5colors,contact5colors)]
 require(delta[0]<=10 and delta[1]<=15)
 ix,=[i for i,_,_ in parts[25] if cc[i][0]==(859,724,874,746)]
 require(disputed[k]['tokens'][25]==disputed[k]['tokens'][4]=='your')
 combined=set(q)|upper;hits=len(combined&target)
 require(100*hits>=87*len(target) and 200*hits>=87*(len(target)+len(combined)))
 require(all(100*len(target&z)>=80*len(z) for z in [upper,set(q)]))
 require(abs(len(combined)/len(target)-1)<=.08 and max(abs(a-b) for a,b in zip(box(combined),box(target)))<=1)
 rec=dict(contact=cc[31][0],role='ability',coverage=hits/len(target),overlap=2*hits/(len(target)+len(combined)),
   target_colors=contact5colors,weight=len(combined)/len(target),hits=hits,area=len(target),
   matches=[dict(glyph='y',origin=25,card=k,source=cc[ix][0],offset=[-521,-27],from_word='your',to_word='your',
    token=4,area=len(upper),fraction=len(target&upper)/len(upper)),
   dict(glyph='RE',card='w028',origin=24,sha=edition['w028']['source_sha256'],source=raw,
    size=scale,anchor=[x,y],method='nearest native sample, uniform',original_core=len(ink),
    original_fringe=len(f),placed_core=len(q),placed_fringe=len(rgba),bounds=native,mask=pair['digest'],
    area=len(q),token=16,from_word='LORE',to_word='LORE',colors=source5colors,delta=delta,
    fraction=len(target&set(q))/len(q))])
 parts[4].append((ix,-521,-27))
 parts[16].append((len(cc),0,0));cc.append((native,q,rgba))
 proof.append(rec);skip.add(31);evidence['matched']=rec
