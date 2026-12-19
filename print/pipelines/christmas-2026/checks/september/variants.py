"""Produce isolated Lua module overlays for this comparison only."""
from pathlib import Path
here = Path(__file__).resolve().parent
r = Path('hypertext/rules.lua').read_text()
l = Path('hypertext/legal.lua').read_text()

def edit(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)

def put(mode, name, source):
    root=here/mode/'hypertext'
    root.mkdir(exist_ok=True,parents=True)
    (root/(name+'.lua')).write_text(source)

put('single','rules',edit(r,'local extra = Tower.draw(state, p, 1)','local extra = 0'))
r=edit(r,'local function can_activate_hand(state, p)','''function R.token(state,p)
  return state.record_wreath==p.index and not state.traded and p.wreaths>0
         and not state.grace and not state.tiebreak
end
local function can_activate_hand(state, p)''')
r=edit(r,'if R.spendable(p) < 1 then return false end',
       'if R.spendable(p) < 1 and not R.token(state,p) then return false end')
r=edit(r,'local next_state, err = activate(state, engine, id, 1, true)','''if intent.token and not R.token(state,p) then
    return reject(state,"activate_hand","Record Wreath unavailable")
  end
  local next_state, err = activate(state, engine, id, intent.token and 0 or 1, true)
  if next_state and intent.token then
    p.wreaths=p.wreaths-1
    state.traded=true  -- retain record_wreath as first-award history
    Events.emit(state.bus,"traded",{player=p.index})
  end''')
r=edit(r,"state.delayed = {}","state.traded = nil; state.delayed = {}")
l=edit(l,"if R.spendable(p) >= 1 then","if R.spendable(p)>=1 or R.token(state,p) then")
l=edit(l,'add({ kind = "activate_hand", card = id })','''if R.spendable(p)>=1 then add({kind="activate_hand",card=id}) end
          if R.token(state,p) then add({kind="activate_hand",card=id,token=true}) end''')
put('wreath','rules',r)
put('wreath','legal',l)

# Common, optional table check. Keep playing a tied game until a shared
# Record, without scoring if someone reaches zero first. No repo edits.
raw=Path('hypertext/rules.lua').read_text()
for name,src in [('kit',raw),('single',(here/'single/hypertext/rules.lua').read_text()),('wreath',r)]:
    t=edit(src,'if #p.hand == 0 then\n    p.wreaths = p.wreaths + 1',
           'if #p.hand == 0 and not state.tiebreak then\n    p.wreaths = p.wreaths + 1')
    put('table/'+name,'rules',t)
put('table/wreath','legal',l)

