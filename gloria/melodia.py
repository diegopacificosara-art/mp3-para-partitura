# Converte hand.py em eventos (altura de CONCERTO do arranjo: comp. 1–35 +2 semitons, Sol->Lá) com adaptações de tessitura
import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from music21 import pitch, interval
from hand import H
from harmony import CH, parse_sym, QUAL
TR_END=35; SEMI=0   # v2: SEM transposição — tonalidades exatamente como na gravação
def semi(bar): return SEMI if bar<=TR_END else 0
def chord_pcs(q):
    bar=int(q//4)+1; half=int((q%4)//2)
    rp,qq,bp=parse_sym(CH[bar][half]); s=semi(bar)
    return [ (rp+s+i)%12 for i in QUAL[qq] ], (rp+s)%12, (bp+s)%12
RANGE={'S':(55,77),'C':(55,77)}   # v2: não adapta notas (fidelidade); tessitura só é sinalizada no relatório
COMF={'S':(62,72),'C':(60,74)}   # solista C#4–C#5 (extremos tolerados; ver relatório), coro C4–D5
SH=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']
def sharp(m): return SH[m%12]+str(m//12-1)
def parse():
    ev={'S':[],'C':[]}; adapt=[]; lowconf=[]
    for role,bar,beat,conf,txt in H:
        q=(bar-1)*4+(beat-1)
        roles=['S','C'] if role=='T' else [role]
        toks=txt.split(); first=True
        for tok in toks:
            if tok.startswith('r:'):
                q+=float(tok.split(':')[1]); continue
            p,d,syl=tok.split(':',2); d=float(d)
            x=p.startswith('x'); p=p.lstrip('x')
            b=int(q//4)+1
            pi=pitch.Pitch(p)
            if semi(b): pi=pi.transpose('M2')
            for r in roles:
                e=dict(q=q,dur=d,p=pi.nameWithOctave,midi=pi.midi,syl=syl,x=x,conf=conf,first=first,orig=p,bar=b)
                lo,hi=RANGE[r]
                if x and e['midi']<60:
                    np_=pitch.Pitch(e['p']).transpose('P8'); e['p']=np_.nameWithOctave; e['midi']=np_.midi
                elif not x and (e['midi']<lo or e['midi']>hi):
                    pcs,root,bass=chord_pcs(q)
                    cands=[m for m in range(lo,hi+1) if m%12 in pcs]
                    best=min(cands,key=lambda m:abs(m-e['midi']))
                    old=e['p']
                    e['midi']=best; e['p']=sharp(best)
                    e['adapt']=old
                    adapt.append((r,b,round(q-(b-1)*4+1,2),syl,p,old,e['p']))
                ev[r].append(e)
            first=False
            q+=d
        if conf=='baixa': lowconf.append((role,bar,beat,txt))
    for r in ev:
        ev[r].sort(key=lambda e:e['q'])
        for a,b in zip(ev[r],ev[r][1:]):
            if a['q']+a['dur']>b['q']+1e-6: a['dur']=b['q']-a['q']
    return ev,adapt,lowconf
if __name__=='__main__':
    ev,ad,lc=parse()
    for a in ad: print('ADAPT',a)
    print(len(ev['S']),len(ev['C']))
    print('S range',min(e['midi'] for e in ev['S'] if not e['x']),max(e['midi'] for e in ev['S']))
    print('C range',min(e['midi'] for e in ev['C'] if not e['x']),max(e['midi'] for e in ev['C']))
    # sobreposições
    for r in ev:
        for a,b in zip(ev[r],ev[r][1:]):
            if a['dur']<=0: print('ZERO',r,a['bar'],a['syl'])
    print('fim S', max(e['q']+e['dur'] for e in ev['S'])/4+1)
