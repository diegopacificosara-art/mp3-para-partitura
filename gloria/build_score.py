import sys, itertools, json, copy, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from music21 import (stream, note, chord, meter, key, tempo, clef, instrument, expressions, dynamics, articulations,
                     metadata, layout, interval, spanner, tie, duration, pitch)
from harmony import CH, parse_sym, QUAL, NAMES, tsym, CONF
from melodia import parse, semi, sharp, TR_END
NBAR=148
EV,ADAPT,LOWC=parse()
def Q(bar,beat=1): return (bar-1)*4+(beat-1)
def chord_at(q):
    bar=int(q//4)+1; half=int((q%4)//2)
    rp,qq,bp=parse_sym(CH[bar][half]); s=semi(bar)
    return (rp+s)%12, qq, (bp+s)%12
def pcs_at(q):
    r,qq,b=chord_at(q); return [(r+i)%12 for i in QUAL[qq]]
def lead():
    out=[]; ss=EV['S']; cc=EV['C']
    allv=sorted([dict(e,role='S') for e in ss]+[dict(e,role='C') for e in cc],key=lambda e:(e['q'],e['role']!='C'))
    for e in allv:
        if e['x']: continue
        if out and abs(out[-1]['q']-e['q'])<1e-6: continue
        if out and out[-1]['q']+out[-1]['dur']>e['q']: out[-1]['dur']=e['q']-out[-1]['q']
        out.append(e)
    return [e for e in out if e['dur']>0]
LEAD=lead()
STAVES={}
def S(name): return STAVES.setdefault(name,[])
def add(name,q,dur,midis,**o):
    if dur<=0: return
    S(name).append(dict(q=q,dur=dur,m=sorted(set(midis)) if midis else [],**o))
_vc={}
def voicing(pcs,lo,hi,n,prev=None,top=None):
    key_=(tuple(pcs),lo,hi,n,tuple(prev) if prev else None,top)
    if key_ in _vc: return _vc[key_]
    cands=[m for m in range(lo,hi+1) if m%12 in pcs]
    best=None
    for comb in itertools.combinations(cands,n):
        cov=len(set(pcs[:3])-{c%12 for c in comb})
        sc=cov*12
        for a,b in zip(comb,comb[1:]):
            if b-a<3: sc+=4
            if b-a>9: sc+=(b-a-9)*0.6
        if len({c%12 for c in comb})<min(n,len(pcs)): sc+=3
        if prev and len(prev)==n: sc+=sum(abs(a-b) for a,b in zip(comb,prev))*0.5
        else: sc+=abs((comb[0]+comb[-1])/2-(lo+hi)/2)*0.3
        if top is not None: sc+=abs(comb[-1]-top)*0.8
        if best is None or sc<best[0]: best=(sc,comb)
    res=list(best[1]) if best else []
    _vc[key_]=res; return res
def halves(b0,b1):
    for b in range(b0,b1+1):
        for h in (0,2): yield Q(b,1+h)
def pad(name,b0,b1,lo,hi,n,dyn=None,merge=True,**o):
    prev=None; first=True
    for q in halves(b0,b1):
        v=voicing(pcs_at(q),lo,hi,n,prev); prev=v
        evs=S(name)
        if merge and evs and not first and evs[-1]['m']==v and abs(evs[-1]['q']+evs[-1]['dur']-q)<1e-6 and evs[-1]['dur']<8:
            evs[-1]['dur']+=2; continue
        add(name,q,2,v,dyn=dyn if first else None,**(o if first else {})); first=False
def bassline(name,b0,b1,lo,hi,rhythm='half',dyn=None,octave_dbl=False,**o):
    first=True
    for q in halves(b0,b1):
        r,qq,bp=chord_at(q)
        cand=[m for m in range(lo,hi+1) if m%12==bp]
        m=cand[0] if cand else lo
        ms=[m,m+12] if octave_dbl else [m]
        if rhythm=='half':
            evs=S(name)
            if evs and not first and evs[-1]['m']==ms and abs(evs[-1]['q']+evs[-1]['dur']-q)<1e-6 and evs[-1]['dur']<4:
                evs[-1]['dur']+=2; continue
            add(name,q,2,ms,dyn=dyn if first else None,**(o if first else {}))
        elif rhythm=='quarter':
            add(name,q,1,ms,dyn=dyn if first else None,**(o if first else {})); add(name,q+1,1,ms)
        elif rhythm=='pizz':
            add(name,q,1,ms,dyn=dyn if first else None,**(o if first else {}))
        elif rhythm=='8ths':
            for k in range(4): add(name,q+k*0.5,0.5,ms,dyn=dyn if (first and k==0) else None,**(o if (first and k==0) else {}))
        elif rhythm=='drive':
            add(name,q,1.5,ms,dyn=dyn if first else None,**(o if first else {})); add(name,q+1.5,0.5,ms)
        first=False
def arp(name,b0,b1,lo,hi,pat=(0,1,2,3,2,1,0,1),sub=0.5,dyn=None,stacc=False,**o):
    first=True
    for q in halves(b0,b1):
        v=voicing(pcs_at(q),lo,hi,4)
        steps=int(2/sub)
        for k in range(steps):
            idx=pat[k%len(pat)]
            add(name,q+k*sub,sub,[v[min(idx,len(v)-1)]],dyn=dyn if first else None,art='stacc' if stacc else None,**(o if first else {}))
            first=False
def melody_dbl(name,b0,b1,shift,lo,hi,dyn=None,**o):
    first=True; q0,q1=Q(b0),Q(b1+1)
    for e in LEAD:
        if q0<=e['q']<q1:
            m=e['midi']+shift
            while m<lo: m+=12
            while m>hi: m-=12
            add(name,e['q'],min(e['dur'],q1-e['q']),[m],dyn=dyn if first else None,**(o if first else {})); first=False
def harm_line(name,b0,b1,lo,hi,below=(3,9),dyn=None,**o):
    first=True; q0,q1=Q(b0),Q(b1+1)
    for e in LEAD:
        if q0<=e['q']<q1:
            pcs=pcs_at(e['q'])
            c=[m for m in range(e['midi']-below[1],e['midi']-below[0]+1) if m%12 in pcs and lo<=m<=hi]
            if not c:
                c=[m for m in range(lo,hi+1) if m%12 in pcs]
                c=[min(c,key=lambda m:abs(m-(e['midi']-5)))] if c else []
            if c:
                m=max(c)
                add(name,e['q'],min(e['dur'],q1-e['q']),[m],dyn=dyn if first else None,**(o if first else {})); first=False
def guide(name,b0,b1,lo,hi,dyn=None,moving=False,**o):
    prev=None; first=True
    for q in halves(b0,b1):
        r,qq,bp=chord_at(q); iv=QUAL[qq]
        targets=[(r+iv[1])%12]+([(r+iv[3])%12] if len(iv)>3 else [(r+iv[2])%12])
        c=[m for m in range(lo,hi+1) if m%12 in targets]
        m=min(c,key=lambda x:abs(x-(prev if prev else (lo+hi)//2)))
        evs=S(name)
        if moving and q%4==2:
            pcs=pcs_at(q); nb=[x for x in range(m-4,m+5) if x%12 in pcs and x!=m and lo<=x<=hi]
            n2=min(nb,key=lambda x:abs(x-m)) if nb else m
            add(name,q,1,[m],dyn=dyn if first else None,**(o if first else {})); add(name,q+1,1,[n2]); prev=n2; first=False; continue
        if evs and not first and evs[-1]['m']==[m] and abs(evs[-1]['q']+evs[-1]['dur']-q)<1e-6 and evs[-1]['dur']<6:
            evs[-1]['dur']+=2
        else: add(name,q,2,[m],dyn=dyn if first else None,**(o if first else {}))
        prev=m; first=False
def offbeat(name,b0,b1,lo,hi,n,dyn=None,**o):
    first=True; prev=None
    for q in halves(b0,b1):
        v=voicing(pcs_at(q),lo,hi,n,prev); prev=v
        for k in (0.5,1.5):
            add(name,q+k,0.5,v,art='stacc',dyn=dyn if first else None,**(o if first else {})); first=False
def rhythm_chords(name,b0,b1,lo,hi,n,pattern=((0,1.5),(1.5,0.5)),dyn=None,art=None,**o):
    first=True; prev=None
    for q in halves(b0,b1):
        v=voicing(pcs_at(q),lo,hi,n,prev); prev=v
        for st,d in pattern:
            add(name,q+st,d,v,art=art,dyn=dyn if first else None,**(o if first else {})); first=False
TIMP_OK={4:40,9:45,11:47,2:50}   # Mi2 Lá2 Si2 Ré3
def timp(b0,b1,mode='hits',dyn=None,**o):
    first=True
    for q in halves(b0,b1):
        r,qq,bp=chord_at(q)
        m=TIMP_OK.get(r)
        if m is None: continue
        if mode=='hits':
            if q%4==0: add('Timp',q,1,[m],dyn=dyn if first else None,art='acc',**(o if first else {})); first=False
        elif mode=='roll':
            evs=S('Timp')
            if evs and not first and evs[-1]['m']==[m] and abs(evs[-1]['q']+evs[-1]['dur']-q)<1e-6:
                evs[-1]['dur']+=2
            else: add('Timp',q,2,[m],trem=3,dyn=dyn if first else None,**(o if first else {}))
            first=False
        elif mode=='drive':
            if q%4==0:
                add('Timp',q,1,[m],dyn=dyn if first else None,art='acc',**(o if first else {})); add('Timp',q+2.5,0.5,[m]); add('Timp',q+3,1,[m]); first=False
def perc(name,b0,b1,pattern,dyn=None,**o):
    first=True
    for b in range(b0,b1+1):
        for st,d,a in pattern:
            add(name,Q(b)+st,d,[72],art=a,dyn=dyn if first else None,**(o if first else {})); first=False
def note1(name,bar,beat,dur,midis,**o): add(name,Q(bar,beat),dur,midis,**o)
def sparkle(name,b0,b1,lo,hi,every=2,dyn=None,**o):
    first=True
    for b in range(b0,b1+1,every):
        pcs=pcs_at(Q(b)); c=[m for m in range(lo,hi+1) if m%12 in pcs]
        e=[x for x in LEAD if Q(b)<=x['q']<Q(b+1)]
        tgt=(e[0]['midi']+24) if e else (lo+hi)//2
        m=min(c,key=lambda x:abs(x-tgt))
        add(name,Q(b),1,[m],dyn=dyn if first else None,**(o if first else {})); first=False
