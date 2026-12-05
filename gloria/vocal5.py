import sys
from export5 import *
# redução para piano de ensaio
sung=set()
for e in LEAD: 
    for b in range(int(e['q']//4)+1,int((e['q']+e['dur']-1e-6)//4)+2): sung.add(b)
for e in LEAD:
    pcs=pcs_at(e['q']); m=e['midi']
    below=[x for x in range(m-12,m-2) if x%12 in pcs and x>=55]
    ch=[m]+sorted(below)[-2:]
    add('RdR',e['q'],e['dur'],ch)
for b in range(1,NBAR+1):
    if b not in sung:
        for q in (Q(b),Q(b,3)): add('RdR',q,2,voicing(pcs_at(q),60,76,3))
bassline('RdL',1,147,36,55,'half',octave_dbl=False)
add('RdL',Q(148),4,[40,52],ferm=True)
for e in S('RdR'):
    if e['q']>=Q(148): e['ferm']=True
S('RdR')[0]['dyn']='p'
VORDER=[o for o in ORDER if o[0] in ('Narr','Sol','Cor')]+[('PianoRed','Piano (ensaio)','Pno.',instrument.Piano,'grand')]
sc=build(VORDER)
sc.write('musicxml',fp=sys.argv[1])
print('ok')
