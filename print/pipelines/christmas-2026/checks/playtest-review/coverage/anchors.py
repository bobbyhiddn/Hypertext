# Extra citations are indexed by position, even when two people speak in the same second.
from check import seconds
from html import escape as esc
when=seconds()
marks={
'F06':[(42,'A pass still leaves a decision about using a Word from hand.'),(1896,'Finish both parts of the pass before Activate.')],
'F07':[(1927,'One player thought six were always needed. Count the active recipe. The EARTH example on the observer sheet can make a Page with five.')],
'F08':[(1076,'A Letter was offered after a later Page. Only a Portion earns Letters for the match.'),(1622,'A suggestion to spend new Letters immediately conflicts with the stage order.')],
'F11':[(220,'The speaker considered dropping the discard and also defended it.')],
'F12':[(1870,'The decision was still hard late in play. The EARTH example compares keeping a needed type with activating for a choice of cards.')],
'F19':[(665,'The first reading has the activator draw.'),(674,'The correction switches the draw to the other seat. Follow the current printed text.')],
'F20':[(1138,'A spoken explanation switched from the bottom three to the top four. With DEEP, check the bottom three.')],
'F21':[(1831,'The reading was still unclear after HEAR. Distinguish adding the first card from looking at the next.')],
'F22':[(1388,'A player asked where to put the active card. Point out a place for Resolve.'),(1439,'The group corrected the eligible pool to the five cards just moved.')],
'F26':[(1976,'The transcript moves from going out to counting. It does not establish whether Grace happened. The separate example shows how a last claim could change the lead.')],
'F27':[(1985,'The spoken calculation combined two rarities. A Glorious costs three points when held.')],
'F28':[(1920,'An unplanned extra draw interfered with going out.'),(2072,'A player described getting stuck at two cards.'),(2088,'The group revisited the suggestion without settling it.')],
'F29':[(2013,'Enjoying a loss is worth preserving.'),(2064,'A comeback stood out in the debrief.'),(2107,'The family game is the goal.')]
}
def extra(key,periods,link):
    out=[]
    for n,wording in marks.get(key,[]):
        a,= [a for a,b,lo,hi,ids,note in periods if int(a)<=n<=int(b) and key in ids.split()]
        point='%02d:%02d'%divmod(when[n-1],60)+' · #'+str(n)
        out.append('<p class="ev">'+link('e'+a,point)+' '+esc(wording)+'</p>')
    return ''.join(out)
