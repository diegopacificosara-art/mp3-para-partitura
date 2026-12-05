# v3 — orquestração cinematográfica sobre a v2 (melodia, harmonia, estrutura, andamento e tonalidades INALTERADOS).
# Parte da orquestração da v2 (importada) e a enriquece por camadas: ostinatos de cordas, metais em vozes abertas,
# fanfarras, contracantos floreados nas madeiras, contracanto de violoncelos, divisi, glissandos de harpa,
# crescendos longos (hairpins), rulos de tímpano e impactos de percussão antes das entradas e da modulação.
from orq2 import *
import orq2
HAIR=[]           # (pauta, q0, q1, 'cresc'|'dim')
HL={}             # destaques por instrumento (relatório)
def hl(names,b0,b1,desc):
    for n in names.split(): HL.setdefault(n,[]).append((b0,b1,desc))
def clear(names,b0,b1,beat0=1,beat1=None):
    q0=Q(b0,beat0); q1=Q(b1+1) if beat1 is None else Q(b1,beat1)
    for n in names.split():
        out=[]
        for e in S(n):
            if q0-1e-6<=e['q']<q1-1e-6: continue
            if e['q']<q0 and e['q']+e['dur']>q0+1e-6: e['dur']=q0-e['q']
            out.append(e)
        S(n)[:]=out
def hair(names,b0,beat0,b1,beat1,kind='cresc'):
    for n in names.split(): HAIR.append((n,Q(b0,beat0),Q(b1,beat1),kind))
# ---------- escala do acorde (tensões diatônicas permitidas) ----------
def chord_tones(q):
    r,qq,bp=chord_at(q); return {(r+i)%12 for i in QUAL[qq]}|{bp}
def cscale(q):
    r,qq,bp=chord_at(q); ct=chord_tones(q); sc=set(scale_at(q)); nd=ct-sc
    out={p for p in sc if not any((p-x)%12 in (1,11) for x in nd)}
    if qq in ('sus4','7sus4'): out.discard((r+4)%12)
    if qq in ('sus2',): out.discard((r+3)%12); out.discard((r+4)%12)
    return out|ct
def cs_step(m,step,q):
    sc=cscale(q); x=m+step
    while x%12 not in sc: x+=step
    return x
# ---------- ostinatos de cordas ----------
OST={'drive8':([0,2,1,0,2,1,0,2],0.5,(0,3,6)),         # 3+3+2 com acentos
     'rock8':([0,2,1,2,0,2,1,2],0.5,(0,4)),
     'spicc16':([0,1,2,1]*4,0.25,(0,4,8,12)),
     'zim16':([0,0,2,0,1,0,2,0]*2,0.25,(0,3,6,8,11,14)),
     'bro8':([0,1,2,3,2,1,2,1],0.5,())}
def ostinato(name,b0,b1,lo,hi,kind='drive8',dyn=None,txt=None,n=3,stacc=True):
    pat,sub,acc=OST[kind]; prev=None; first=True; v=None
    for b in range(b0,b1+1):
        for k,idx in enumerate(pat):
            t=k*sub; q=Q(b)+t
            if k==0 or abs(t-2)<1e-6:
                v=voicing(pcs_at(q),lo,hi,n,prev)
                if v and v[-1]-v[0]>12:        # banca r1: ostinato em posição fechada (sem saltos > 8ª)
                    c0=prev[0] if prev else v[0]
                    best=None
                    for base in range(lo,hi-11):
                        w=voicing(pcs_at(q),base,base+12,n)
                        if len(w)==n and w[-1]-w[0]<=12:
                            sc=abs(w[0]-c0)
                            if best is None or sc<best[0]: best=(sc,w)
                    if best: v=best[1]
                prev=v
            a='acc' if k in acc else ('stacc' if stacc else None)
            o=dict(dyn=dyn,txt=txt) if first else {}
            add(name,q,sub,[v[min(idx,len(v)-1)]],art=a,**o); first=False
# ---------- metais em vozes abertas ----------
def open_voicing(q,lo,hi,n):
    pcs=pcs_at(q); r,qq,bp=chord_at(q)
    b=next(m for m in range(lo,lo+12) if m%12==bp); v=[b]; used={bp}
    while len(v)<n:
        c=[m for m in range(v[-1]+5,v[-1]+11) if m%12 in pcs and m<=hi]
        if not c: c=[m for m in range(v[-1]+3,hi+1) if m%12 in pcs][:1]
        if not c: break
        c.sort(key=lambda m:(m%12 in used, -(m%12==(r+QUAL[qq][1])%12), m-v[-1]))
        v.append(c[0]); used.add(c[0]%12)
    return v
RHB={'sus':[(0,2,'ten')],'stab':[(0,1.5,'acc'),(1.5,0.5,'stacc')],'hit':[(0,1,'marc')],'pulse':[(0,1,'acc'),(1,0.5,'stacc'),(1.5,0.5,'stacc')]}
def brass_open(name,b0,b1,lo,hi,n,dyn=None,txt=None,rh='sus'):
    first=True
    for q in halves(b0,b1):
        v=open_voicing(q,lo,hi,n)
        for st,d,a in RHB[rh]:
            o=dict(dyn=dyn,txt=txt) if first else {}
            ev=S(name)
            if rh=='sus' and not first and ev and ev[-1]['m']==v and abs(ev[-1]['q']+ev[-1]['dur']-q)<1e-6 and ev[-1]['dur']<4:
                ev[-1]['dur']+=2; continue
            add(name,q+st,d,v,art=a,**o); first=False
# ---------- fanfarra (figura rítmica sobre notas do acorde, contorno ascendente) ----------
FANF={'A':[(0,0.75,'acc'),(0.75,0.25,None),(1,1,'ten'),(2,0.5,'stacc'),(2.5,0.5,'stacc'),(3,1,'marc')],
      'B':[(0,0.5,'acc'),(0.5,0.25,None),(0.75,0.25,None),(1,1,'ten'),(2,2,'marc')],
      'C':[(0,1.5,'acc'),(1.5,0.5,None),(2,2,'ten')],
      'D':[(0,0.75,'acc'),(0.75,0.25,None),(1,0.75,'acc'),(1.75,0.25,None),(2,2,'marc')]}
def fanfare(name,bar,kind,lo,hi,n=1,dyn=None,txt=None,start=None):
    m=start if start else lo+(hi-lo)//3; first=True
    for st,d,a in FANF[kind]:
        q=Q(bar)+st; pcs=pcs_at(q)
        c=[x for x in range(m,hi+1) if x%12 in pcs]
        if d<=0.25: top=c[0] if c else m        # anacruse repete/antecipa
        else:
            c2=[x for x in c if x>m] if not first else c
            top=(c2[0] if c2 else c[0]) if c else m
        if top>hi: top-=12
        ms=[top] if n==1 else sorted(set([top]+voicing(pcs,top-9,top-1,n-1)))
        o=dict(dyn=dyn,txt=txt) if first else {}
        add(name,q,d,ms,art=a,**o); first=False; m=top
# ---------- contracanto floreado ----------
RH={'move':[[1,0.5,0.5],[0.5,0.5,1],[0.75,0.25,0.5,0.5],[1.5,0.5],[0.5,0.5,0.5,0.5],[1,0.25,0.25,0.5],[0.5,0.25,0.25,1]],
    'slow':[[2],[1.5,0.5],[1,1],[2],[1,0.5,0.5]],
    'lyric':[[1.5,0.5],[1,0.5,0.5],[2],[0.5,0.5,1],[1,1]]}
def florid(name,b0,b1,lo,hi,dyn=None,txt=None,style='move',busy=3,seed=0,art_long='ten'):
    prev=None; first=True; k=seed; dirn=1
    for q in halves(b0,b1):
        r,qq,bp=chord_at(q); iv=QUAL[qq]; pcs=[(r+i)%12 for i in iv]
        pref=[(r+iv[1])%12]+[(r+i)%12 for i in iv[3:]]
        cands=[m for m in range(lo,hi+1) if m%12 in pcs]
        ref=prev if prev is not None else (lo+hi)//2
        cur=min(cands,key=lambda x:abs(x-ref)+(0 if x%12 in pref else 1.5))
        o=dict(dyn=dyn,txt=txt) if first else {}
        nb=len(lead_onsets(q,q+2))
        if nb>=busy:
            ev=S(name)
            if ev and not first and ev[-1]['m']==[cur] and abs(ev[-1]['q']+ev[-1]['dur']-q)<1e-6 and ev[-1]['dur']<4: ev[-1]['dur']+=2
            else: add(name,q,2,[cur],art=art_long,**o)
            prev=cur
        else:
            rh=RH[style][k%len(RH[style])]; k+=1
            le=lead_onsets(q-2,q+2)
            if len(le)>=2: dirn=-1 if le[-1]['midi']>le[0]['midi'] else 1
            if cur>=hi-3: dirn=-1
            elif cur<=lo+3: dirn=1
            path=[cur]; m=cur
            for _ in rh[1:]:
                nx=cs_step(m,dirn,q)
                if nx>hi or nx<lo: dirn=-dirn; nx=cs_step(m,dirn,q)
                path.append(nx); m=nx
            t=q; evs=[]
            for j,(mm,d) in enumerate(zip(path,rh)):
                e=dict(q=t,dur=d,m=[mm],**(o if j==0 else {})); S(name).append(e); evs.append(e); t+=d
            if len(evs)>1: evs[0]['slur_start']=True; evs[-1]['slur_end']=True
            prev=path[-1]
        first=False
# ---------- divisi de violinos: melodia 8ª acima + voz inferior do acorde ----------
def melody_div(name,b0,b1,shift,lo,hi,dyn=None,txt='div.'):
    first=True; q0,q1=Q(b0),Q(b1+1)
    for e in LEAD:
        if q0<=e['q']<q1:
            top=e['midi']+shift
            while top<lo: top+=12
            while top>hi: top-=12
            pcs=pcs_at(e['q']); c=[m for m in range(top-9,top-2) if m%12 in pcs]
            ms=[max(c),top] if (c and e['dur']>=0.5) else [top]
            add(name,e['q'],min(e['dur'],q1-e['q']),ms,**(dict(dyn=dyn,txt=txt) if first else {})); first=False
def copy_shift(src,dst,b0,b1,shift,lo,hi,dyn=None,txt=None):
    first=True; prevm=None
    for e in sorted([x for x in S(src) if Q(b0)<=x['q']<Q(b1+1)],key=lambda x:x['q']):
        ms=[]
        for m in e['m']:
            m+=shift
            opts=[m+12*k for k in range(-3,4) if lo<=m+12*k<=hi]      # banca r1: oitava mais próxima da nota anterior
            m=min(opts,key=lambda x:abs(x-(prevm if prevm is not None else x))+abs(x-(m))*0.01) if opts else m
            ms.append(m); prevm=m
        ne=dict(q=e['q'],dur=e['dur'],m=sorted(set(ms)),art=e.get('art'),slur_start=e.get('slur_start'),slur_end=e.get('slur_end'))
        if first: ne['dyn']=dyn; ne['txt']=txt; first=False
        S(dst).append(ne)
# ---------- escalas rápidas (16as) para a chegada de seções ----------
def run(name,bar,beat,nbeats,hi,dyn=None,txt=None,sub=0.25,arrive=None):
    q=Q(bar,beat); qe=q+nbeats; steps=int(round(nbeats/sub))
    tgt_pcs=pcs_at(min(qe,Q(NBAR,3)))
    a=max(m for m in range(hi-12,hi+1) if m%12 in tgt_pcs)
    seq=[]; m=a
    for _ in range(steps):
        m=cs_step(m,-1,q); seq.append(m)
    seq=seq[::-1]; evs=[]
    for i,mm in enumerate(seq):
        e=dict(q=q+i*sub,dur=sub,m=[mm]); 
        if i==0: e['dyn']=dyn; e['txt']=txt; e['slur_start']=True
        S(name).append(e); evs.append(e)
    evs[-1]['slur_end']=True
    if arrive: add(name,qe,arrive,[a],art='acc')
# ---------- harpa: glissando ----------
def gliss(name,bar,beat,dur,lo,hi,dyn=None,down=False,txt='gliss.'):
    q=Q(bar,beat); pcs=pcs_at(q)
    a=[m for m in range(lo,lo+12) if m%12 in pcs][0]; b=[m for m in range(hi-11,hi+1) if m%12 in pcs][-1]
    if down: a,b=b,a
    d1=dur/2
    clear(name,bar,bar,beat0=beat,beat1=beat+dur) if beat+dur<=5 else None
    add(name,q,d1,[a],gl='start',txt=txt,dyn=dyn); add(name,q+d1,dur-d1,[b],gl='end')
# ---------- percussão: rulos com crescendo, impactos, padrão épico ----------
TIMP_SET={40,45,47,50}
def timp_pitch(q):
    r,qq,bp=chord_at(q)
    if 36*4<=q+4<38*4 and int(q//4)+1 in (36,37): return 46
    if r in TIMP_OK: return TIMP_OK[r]
    ct=[(r+i)%12 for i in QUAL[qq]]
    for pc in (ct[2],ct[1]) + tuple(ct[3:]):
        for m in TIMP_SET:
            if m%12==pc: return m
    return None
def roll(bar0,beat0,bar1,beat1,dyn,kind='cresc',txt=None,cym=True,cymtxt='prato susp., baq. macia'):
    q0,q1=Q(bar0,beat0),Q(bar1,beat1)
    clear('Timp',bar0,bar1,beat0=beat0,beat1=beat1) if bar0==bar1 else (clear('Timp',bar0,bar0,beat0=beat0),clear('Timp',bar0+1,bar1-1) if bar1-1>=bar0+1 else None,clear('Timp',bar1,bar1,beat1=beat1))
    t=q0; evs=[]
    while t<q1-1e-6:
        d=min(2-(t%2) if t%2 else 2,q1-t); m=timp_pitch(t)
        if m is None: t+=d; continue
        e=dict(q=t,dur=d,m=[m],trem=3); S('Timp').append(e); evs.append(e); t+=d
    for a,b in zip(evs,evs[1:]):
        if a['m']==b['m'] and abs(a['q']+a['dur']-b['q'])<1e-6: a['tie_next']=True; b['tie_prev']=True
    if evs: evs[0]['dyn']=dyn; evs[0]['txt']=txt
    HAIR.append(('Timp',q0,q1,kind))
    if cym:
        S('Prat')[:]=[e for e in S('Prat') if not (q0-1e-6<=e['q']<q1-1e-6 and e.get('trem'))]
        t=q0; first=True; ce=[]
        while t<q1-1e-6:
            d=min(2-(t%2) if t%2 else 2,q1-t); e=dict(q=t,dur=d,m=[72],trem=3)
            if first: e['dyn']=dyn; e['txt']=cymtxt; first=False
            S('Prat').append(e); ce.append(e); t+=d
        for a,b in zip(ce,ce[1:]): a['tie_next']=True; b['tie_prev']=True
        HAIR.append(('Prat',q0,q1,kind))
def impact(bar,dyn='f',beat=1,cym=True,bd=True,tp=True):
    q=Q(bar,beat)
    if cym:
        S('Prat')[:]=[e for e in S('Prat') if abs(e['q']-q)>1e-6]; add('Prat',q,2,[72],art='acc',dyn=dyn,txt='pratos a2')
    if bd:
        S('Bumbo')[:]=[e for e in S('Bumbo') if abs(e['q']-q)>1e-6]; add('Bumbo',q,1,[72],art='marc',dyn=dyn)
    if tp:
        m=timp_pitch(q)
        if m:
            S('Timp')[:]=[e for e in S('Timp') if abs(e['q']-q)>1e-6]; add('Timp',q,1,[m],art='marc',dyn=dyn)
EPIC_BD=[(0,1,'acc'),(1.5,0.5,None),(2,1,'acc'),(3.5,0.5,None)]
def epic_timp(b0,b1,dyn=None,txt=None):
    clear('Timp',b0,b1); first=True
    for b in range(b0,b1+1):
        for st,d,a in [(0,0.5,'acc'),(0.5,0.5,None),(1.5,0.5,None),(2,0.5,'acc'),(3,0.5,None),(3.5,0.5,None)]:
            m=timp_pitch(Q(b)+st)
            if m is None: continue
            add('Timp',Q(b)+st,d,[m],art=a,**(dict(dyn=dyn,txt=txt) if first else {})); first=False
def bell(bar,beat=1,dyn=None,dur=2,txt=None):
    q=Q(bar,beat); pcs=pcs_at(q); r,qq,bp=chord_at(q)
    m=[x for x in range(60,77) if x%12==r][0]; add('Camp',q,dur,[m],dyn=dyn,txt=txt)
FEAT3=[]
def feat3(b0,b1,desc): FEAT3.append((b0,b1,desc))

# =====================================================================================
# Enriquecimento de seções em tutti (refrões, coro forte, final)
def tutti3(b0,b1,dyn,vc_counter=True,stab=True,epic=False):
    clear('Vn1 Vn2 Va Vc Cb Tbn',b0,b1)
    melody_div('Vn1',b0,b1,12,67,93,dyn=dyn,txt='div. a 2')
    ostinato('Vn2',b0,b1,57,76,'spicc16' if dyn in('f','ff') else 'drive8',dyn='mf',txt='ostinato, spiccato',n=3)
    ostinato('Va',b0,b1,50,67,'drive8',dyn='mf',txt='ostinato 3+3+2',n=3)
    if vc_counter:
        florid('Vc',b0,b1,50,67,dyn=dyn,txt='contracanto, cantabile',style='lyric',busy=4)
        bassline('Cb',b0,b1,28,48,'drive',dyn=dyn)
    else:
        bassline('Vc',b0,b1,36,55,'drive',dyn=dyn); bassline('Cb',b0,b1,28,48,'half',dyn=dyn)
    brass_open('Tbn',b0,b1,40,67,3,dyn='mf' if dyn!='ff' else 'f',txt='vozes abertas',rh='stab' if stab else 'sus')
    perc('Bumbo',b0,b1,EPIC_BD,dyn='mf') if epic else None
    if epic: clear('Bumbo',b0,b1); perc('Bumbo',b0,b1,EPIC_BD,dyn='mf')
    hl('Vn1',b0,b1,'divisi a 2 com a melodia 8ª acima'); hl('Vn2 Va',b0,b1,'ostinato rítmico (spiccato / 3+3+2)')
    if vc_counter: hl('Vc',b0,b1,'contracanto cantabile em região de tenor'); hl('Cb',b0,b1,'baixo em ritmo pontuado')
    hl('Tbn',b0,b1,'acordes em vozes abertas, ritmo de “stab”')

# ===================== INTRODUÇÃO 1–10 =====================
gliss('HpR',1,1,1,55,79,dyn='p')
hl('Harp',1,1,'glissando de abertura')
clear('Fl',1,4); florid('Fl',1,4,72,86,dyn='pp',txt='dolce, contracanto',style='slow')
clear('Cl',7,10); florid('Cl',7,10,58,74,dyn='pp',txt='dolce — responde às trompas',style='lyric')
hl('Fl',1,4,'contracanto dolce na introdução'); hl('Cl',7,10,'linha lírica respondendo ao soli de trompas')
clear('Va',5,10); ostinato('Va',5,10,52,67,'bro8',dyn='pp',txt='ondulante, legato',n=4,stacc=False)
hl('Va',5,10,'figura ondulante em colcheias sob o soli de trompas')
hair('Vn1 Vn2 Va Vc Cb',9,1,10,4,'cresc')
roll(10,1,11,1,'pp',txt='rulo, cresc.')
gliss('HpR',10,3,2,55,84,dyn='mp')
# ===================== 11–18 coral suave =====================
clear('Vn1 Vn2 Va Vc',11,18)
pad('Vn1',11,18,74,88,2,dyn='pp',txt='div., flautando (acima das crianças)')
pad('Vn2',11,18,55,67,2,dyn='pp')
ostinato('Va',11,18,48,64,'bro8',dyn='pp',txt='ondulante',n=4,stacc=False)
florid('Vc',11,18,48,62,dyn='p',txt='contracanto, espressivo',style='slow',busy=4)
clear('Fl',12,18); florid('Fl',12,18,74,88,dyn='p',txt='contracanto floreado')
answer(['Ob'],11,18,RNG,style='lyric',dyn='p',txt='resposta')
hl('Vc',11,18,'contracanto expressivo sob o coral'); hl('Fl',12,18,'contracanto floreado'); hl('Ob',11,18,'respostas líricas nos respiros do coral')
hair('Vn1 Vn2 Va Vc Cb',18,1,18,5,'cresc'); roll(18,1,19,1,'p',txt='cresc.',cym=False)
# ===================== 19–21 ponte (soli de trompas) =====================
clear('Vn2 Va Vc Cb',19,20)
ostinato('Vn2',19,20,59,76,'spicc16',dyn='mf',txt='spiccato'); ostinato('Va',19,20,52,67,'zim16',dyn='mf')
bassline('Vc',19,20,36,55,'drive',dyn='f'); bassline('Cb',19,20,28,43,'half',dyn='f')
clear('Tbn',19,20); brass_open('Tbn',19,20,40,64,3,dyn='mp',txt='vozes abertas'); hair('Tbn',19,1,20,5,'cresc')
run('Fl',20,3,2,86,dyn='f'); run('Ob',20,3,2,79); run('Cl',20,3,2,74)
gliss('HpR',20,4,1,55,84,dyn='f')
hair('Vn2 Va',21,1,21,4,'dim')
hl('Vn2 Va',19,20,'ostinato de semicolcheias sob o soli de trompas'); hl('Fl Ob Cl',20,20,'escala rápida em 16as para a chegada do c. 21')
# ===================== 21–28 Estrofe 1 =====================
clear('Cl',21,24); florid('Cl',21,24,57,72,dyn='p',txt='contracanto floreado')
clear('Va',21,28); ostinato('Va',21,28,50,64,'rock8',dyn='p',txt='pizz.',n=3)
answer(['Fl','Fg'],25,28,{**RNG,'Fg':(45,60)},style='lyric',dyn='p',txt='resposta')
roll(28,1,29,1,'p',txt='cresc.'); hair('Vn1 Vn2 Vc Cb',28,1,28,5,'cresc'); gliss('HpR',28,4,1,55,84,dyn='mf')
hl('Cl',21,24,'contracanto floreado sob a solista'); hl('Va',21,28,'ostinato em pizzicato'); hl('Fg',25,28,'respostas graves à solista')
# ===================== 29–35 resposta do coro =====================
clear('Vn1 Vn2 Va Tbn',29,35)
melody_div('Vn1',29,35,12,67,93,dyn='f')
ostinato('Vn2',29,35,57,76,'spicc16',dyn='mf',txt='arco, spiccato'); ostinato('Va',29,35,52,67,'drive8',dyn='mf',txt='arco')
brass_open('Tbn',29,35,40,64,3,dyn='mf',txt='vozes abertas',rh='stab')
clear('Bumbo',29,34); perc('Bumbo',29,34,EPIC_BD,dyn='mf')
impact(29,'f')
roll(35,1,36,1,'mf',txt='cresc.'); hair('Vn1 Vn2 Va Vc Cb Tbn Hn34',35,1,35,5,'cresc')
run('Fl',35,3,2,86); run('Cl',35,3,2,74); run('Ob',35,3,2,79)
hl('Vn2',29,35,'ostinato spiccato em semicolcheias'); hl('Tbn',29,35,'acordes abertos em “stab”'); hl('Timp Prat',35,35,'rulo crescendo para a modulação')
feat3(35,36,'Crescendo de toda a orquestra (rulo de tímpano + prato suspenso + escalas de madeiras) para a modulação')
# ===================== 36–37 ponte de modulação =====================
clear('Vn1 Vn2 Va Vc Cb',36,37)
pad('Vn1',36,37,67,84,2,dyn='f',txt='trem.',trem=3)
ostinato('Vn2',36,37,58,75,'spicc16',dyn='f'); ostinato('Va',36,37,51,67,'zim16',dyn='f')
bassline('Vc',36,37,36,55,'drive',dyn='f',octave_dbl=True); bassline('Cb',36,37,28,43,'half',dyn='f')
impact(36,'ff')
hair('Vn1 Vn2 Va Vc Cb Tbn Tpt',37,3,37,5,'dim')
hl('Vn1',36,37,'tremolo nos acordes de Mi♭'); hl('Vn2 Va',36,37,'ostinato em 16as na modulação')
# ===================== 38–42 narração =====================
gliss('HpR',38,1,1,52,88,dyn='p')
clear('Vn1 Vn2',38,42)
pad('Vn1',38,42,76,90,2,dyn='pp',txt='div., sul tasto')
ostinato('Vn2',38,42,59,76,'bro8',dyn='pp',txt='ondulante, legato',n=4,stacc=False)
clear('Fl',38,42); florid('Fl',39,42,72,86,dyn='pp',txt='dolce',style='slow')
hl('Vn2',38,42,'figura ondulante sob a narração')
# ===================== 43–45 pré-refrão =====================
clear('Vn2 Va',43,45)
ostinato('Vn2',43,45,59,76,'drive8',dyn='mp',txt='ostinato'); ostinato('Va',43,45,52,67,'drive8',dyn='mp')
hair('Vn1 Vn2 Va Vc Cb Fl Ob Cl Fg',43,1,45,1,'cresc')
roll(44,1,46,1,'p',txt='rulo, cresc. poco a poco')
clear('Fl',45,45); ph('Fl',45,1,"E5:1 F#5:1"); run('Fl',45,3,2,88)
gliss('HpR',45,4,1,55,86,dyn='f')
feat3(43,46,'Crescendo longo de dois compassos e meio (ostinato de cordas + rulo de tímpano) até o impacto do Refrão 1')
# ===================== 46–53 Refrão 1 =====================
tutti3(46,53,'f',epic=True)
impact(46,'f'); impact(50,'f',tp=False); bell(46,dyn='f',txt='l.v.'); bell(50)
copy_shift('Vc','Fg',46,53,-12,40,60,dyn='mf',txt='com os vc.')
gliss('HpR',49,4,1,55,84)
hair('Vn1 Vn2 Va Vc Cb',53,3,53,5,'dim')
hl('Camp',46,50,'sinos de Natal nos inícios de frase do refrão'); hl('Fg',46,53,'dobra o contracanto dos violoncelos')
# ===================== 54–58 pergunta e resposta =====================
clear('Vn2',54,58); ostinato('Vn2',54,58,57,72,'rock8',dyn='mp',txt='pizz.')
for e in [x for x in EV['C'] if Q(54)<=x['q']<Q(59) and not x['x']]:
    prevs=[x for x in EV['C'] if x['q']<e['q'] and x['q']>e['q']-1.01]
    if not prevs:
        m=timp_pitch(e['q'])
        if m: add('Timp',e['q'],1,[m],art='acc',dyn='mp')
hl('Vn2',54,58,'ostinato em pizzicato'); hl('Timp',54,58,'toques nas respostas “Jesus!” do coro')
# ===================== 59–68 Estrofe 2 =====================
clear('Vn2',59,66); ostinato('Vn2',59,66,59,76,'bro8',dyn='pp',txt='ondulante, legato',n=4,stacc=False)
clear('HpR',59,66); arp('HpR',59,66,62,86,pat=(0,2,1,3),sub=0.5,dyn='p')
clear('Vn2 Va',67,68); ostinato('Vn2',67,68,59,76,'drive8',dyn='mf',txt='cresc.'); ostinato('Va',67,68,52,67,'drive8',dyn='mf')
roll(67,1,69,1,'mp',txt='cresc.'); hair('Vn1 Vn2 Va Vc Cb Hn12 Hn34 Tbn',67,1,68,5,'cresc')
run('Fl',68,3,2,86); run('Cl',68,3,2,74); gliss('HpR',68,4,1,55,84,dyn='f')
hl('Vn2',59,66,'figura ondulante sob o solo de trompa'); hl('Harp',59,66,'arpejos em colcheias')
# ===================== 69–74 coro forte =====================
tutti3(69,74,'f',epic=True)
impact(69,'f')
clear('Tbn',73,74); brass_open('Tbn',73,74,40,64,3,dyn='f',rh='sus'); hair('Tbn',73,1,74,5,'dim')
hair('Vn1 Vn2 Va Vc Cb',74,1,74,5,'dim')
roll(74,1,75,1,'f',kind='dim',txt='dim.',cym=True,cymtxt='prato susp., dim.')
# ===================== 75–83 interlúdio (só cordas) =====================
clear('Vn1 Vn2 Va',75,81)
pad('Vn1',75,81,71,86,2,dyn='pp',txt='con sord., div., dolce')
ostinato('Vn2',75,81,59,76,'bro8',dyn='pp',txt='con sord., ondulante',n=4,stacc=False)
florid('Va',75,81,52,67,dyn='pp',txt='con sord., espressivo — contracanto',style='lyric')
hair('Vn1 Vn2 Va',75,1,78,5,'cresc'); hair('Vn1 Vn2 Va Vc Cb',79,1,81,5,'dim')
hl('Va',75,81,'contracanto expressivo no interlúdio'); hl('Vn2',75,81,'figura ondulante con sord.')
feat3(75,81,'Interlúdio só de cordas com textura em camadas: pad agudo div. (Vl. I), ondulação (Vl. II), contracanto (Vla.), pedal (Vc./Cb.)')
roll(83,1,84,1,'p',txt='cresc.'); hair('Vn1 Vn2 Va Vc Cb',83,1,83,5,'cresc')
# ===================== 84–92 ponte =====================
clear('Vn1 Vn2',84,92)
florid('Vn1',84,92,74,88,dyn='mp',txt='contracanto',style='lyric',busy=4)
ostinato('Vn2',84,92,57,74,'drive8',dyn='mp',txt='ostinato')
clear('HpR',84,92); arp('HpR',84,92,62,86,pat=(0,2,1,3),sub=0.5,dyn='mf')
hair('Vn1 Vn2 Va Vc Cb',92,1,92,5,'cresc')
hl('Vn1',84,92,'contracanto lírico acima da solista'); hl('Vn2',84,92,'ostinato em colcheias')
# ===================== 93–100 pré-refrão =====================
clear('Vn1 Vn2 Va Tbn',93,100)
melody_div('Vn1',93,100,12,67,93,dyn='mf')
ostinato('Vn2',93,100,57,76,'spicc16',dyn='mf',txt='spiccato'); ostinato('Va',93,100,52,67,'drive8',dyn='mf')
brass_open('Tbn',93,98,40,64,3,dyn='mp',txt='vozes abertas',rh='stab'); ph('Tbn',99,1,"B2+E3+F#3:4:- B2+D#3+A3:4:>",dyn='f')
clear('Bumbo',97,100); perc('Bumbo',97,100,EPIC_BD,dyn='mf')
hair('Vn1 Vn2 Va Vc Cb Fl Ob Cl Hn34 Tbn',97,1,100,5,'cresc')
roll(99,1,101,1,'mf',txt='cresc.')
clear('Fl Cl',100,100); ph('Fl',100,1,"A5:2"); run('Fl',100,3,2,88); ph('Cl',100,1,"A4:2"); run('Cl',100,3,2,76)
gliss('HpR',100,4,1,55,86,dyn='f')
feat3(97,101,'Crescendo longo de quatro compassos (ostinato spiccato + bumbo + rulo) até o Refrão final')
# ===================== 101–109 refrão final =====================
tutti3(101,109,'mf',epic=True)
impact(101,'f'); impact(105,'f',tp=False); bell(101,dyn='f',txt='l.v.'); bell(105)
copy_shift('Vc','Fg',101,109,-12,40,60,dyn='mf',txt='com os vc.')
gliss('HpR',104,4,1,55,84); gliss('HpR',108,4,1,55,84)
# ===================== 110–125 =====================
tutti3(110,113,'f',epic=True); impact(110,'f')
clear('Vn1 Vn2 Va Vc Cb Tbn',114,125)
melody_div('Vn1',114,125,12,67,93,dyn='f')
ostinato('Vn2',114,125,57,76,'spicc16',dyn='mf',txt='spiccato'); ostinato('Va',114,125,52,67,'drive8',dyn='mf')
florid('Vc',114,123,50,67,dyn='f',txt='contracanto',style='lyric',busy=4); bassline('Vc',124,125,36,55,'drive')
bassline('Cb',114,125,28,48,'drive',dyn='f')
brass_open('Tbn',114,119,40,64,3,dyn='mp',txt='vozes abertas',rh='sus'); brass_open('Tbn',120,125,40,64,3,dyn='mf',rh='stab')
clear('Bumbo',120,125); perc('Bumbo',120,125,EPIC_BD,dyn='mf')
roll(124,1,126,1,'mf',txt='cresc.'); hair('Vn1 Vn2 Va Vc Cb Hn12 Hn34 Tbn Tba',124,1,125,5,'cresc')
run('Fl',125,3,2,88); run('Cl',125,3,2,76); gliss('HpR',125,4,1,55,86,dyn='f')
hl('Vc',114,123,'contracanto em região de tenor')
# ===================== 126–133 final =====================
tutti3(126,132,'ff',epic=True); impact(126,'ff'); impact(130,'ff',tp=False); bell(126,dyn='ff',txt='l.v.'); bell(130)
copy_shift('Vc','Fg',126,132,-12,40,60,dyn='f',txt='com os vc.')
epic_timp(126,132,dyn='ff',txt='ostinato épico')
hl('Timp',126,132,'ostinato épico em colcheias'); hl('Bumbo',126,132,'padrão épico')
roll(133,1,134,1,'f',txt='cresc.'); hair('Vn1 Vn2 Va Vc Cb Tbn',133,1,133,5,'cresc')
clear('Vn2 Va',133,133); ostinato('Vn2',133,133,57,76,'spicc16',dyn='ff'); ostinato('Va',133,133,52,67,'zim16',dyn='ff')
# ===================== 134–138 “Glória a Deus” =====================
clear('Vn1 Vn2 Va Vc Tbn',134,138)
melody_div('Vn1',134,138,12,67,96,dyn='ff')
ostinato('Vn2',134,137,57,76,'spicc16',dyn='f',txt='spiccato'); ostinato('Va',134,137,52,67,'drive8',dyn='f')
pad('Vn2',138,138,62,79,2); pad('Va',138,138,52,67,2)
florid('Vc',134,138,50,67,dyn='ff',txt='contracanto',style='lyric',busy=4)
brass_open('Tbn',134,138,40,64,3,dyn='ff',txt='vozes abertas',rh='sus')
impact(134,'ff'); epic_timp(134,137,dyn='ff'); clear('Bumbo',134,137); perc('Bumbo',134,137,EPIC_BD,dyn='f')
hl('Vc',134,138,'contracanto heroico'); hl('Tbn',134,138,'coral de trombones em vozes abertas')
# ===================== 139–141 =====================
clear('Vc',139,141); florid('Vc',139,141,48,62,dyn='p',txt='espressivo',style='slow',busy=4)
hl('Vc',139,141,'linha expressiva no subito p')
# ===================== 142–148 coda =====================
gliss('HpR',142,1,1,55,88,dyn='p')
hair('Vn1 Vn2 Va Vc Cb Hn12 Hn34 Tbn',144,1,144,5,'cresc')
roll(144,1,145,1,'mp',txt='cresc.')
run('Fl',144,3,2,88); run('Ob',144,3,2,79); gliss('HpR',144,4,1,55,86,dyn='f')
clear('Vn1 Vn2 Va',145,147)
melody_div('Vn1',145,147,12,67,96,dyn='f')
ostinato('Vn2',145,147,57,76,'spicc16',dyn='f'); ostinato('Va',145,147,52,67,'drive8',dyn='f')
impact(145,'f')
gliss('HpR',147,4,1,55,88)
hl('Harp',142,147,'glissandos na coda'); hl('Vn2 Va',145,147,'ostinato até o acorde final')
feat3(144,145,'Crescendo final (rulo, hairpins em toda a orquestra, escala de madeiras, glissando) até o tutti do c. 145')
# ===================== madeiras: descantes floreados nos refrões =====================
for b0,b1,dy in ((50,53,'f'),(105,109,'f'),(114,119,'mf'),(130,132,'ff')):
    clear('Fl',b0,b1); florid('Fl',b0,b1,76,91,dyn=dy,txt='descante floreado',style='move',busy=4,seed=b0)
    hl('Fl',b0,b1,'descante floreado acima do coro')
for b0,b1,dy in ((69,72,'mf'),(110,113,'mf')):
    clear('Cl',b0,b1); florid('Cl',b0,b1,58,77,dyn=dy,txt='contracanto',style='move',busy=4,seed=b0+3)
    hl('Cl',b0,b1,'contracanto em colcheias/semicolcheias')
clear('Ob',84,86); florid('Ob',84,86,65,79,dyn='p',txt='contracanto dolce',style='lyric',busy=4); hl('Ob',84,86,'contracanto dolce na ponte')
# ===================== trompas: linha de tenor (3–4) no refrão final =====================
clear('Hn34',101,109); florid('Hn34',101,109,47,62,dyn='mf',txt='a2, linha de tenor',style='lyric',busy=4)
hl('Hn34',101,109,'linha de tenor própria no Refrão final (contra a melodia das 1–2)')
feat3(101,109,'Trompas 3–4 ganham linha de tenor própria sob a melodia das trompas 1–2 e trompetes')
# ===================== trompetes: fanfarra =====================
fanfare('Tpt',21,'C',62,74,n=2,dyn='mf',txt='fanfarra')
hair('Tpt',21,1,21,4,'dim')
hl('Tpt',21,21,'fanfarra fechando a ponte instrumental')
for e in S('Tpt'):
    if Q(21)<=e['q']<Q(22) and e['q']+e['dur']>Q(21,4.5): e['dur']=Q(21,4.5)-e['q']
# ===================== correções harmônicas pontuais (notas de orquestra herdadas da v2) =====================
clear('Tpt',37,37); ph('Tpt',37,1,"G4+Bb4+Db5:2:> G4+Bb4+D5:0.5:. r:1.5")
clear('Tbn',100,100); ph('Tbn',100,1,"B2+E3+A3:2:- B2+D#3+A3:2:>")
clear('Ob',100,100); ph('Ob',100,1,"E5:2 D#5:2")
# passagem final de segurança: nota longa (> 1/2 tempo) fora da escala do acorde e que NÃO dobra a melodia -> nota do acorde mais próxima
from regras import cscale as _cs
FIXES=[]
def _lead_pc(q):
    return {e['midi']%12 for e in LEAD if e['q']-1e-6<=q<e['q']+e['dur']-1e-6}
for _nm,_evs in STAVES.items():
    if _nm in ('Sol','Cor','Narr','Guiz','Prat','Bumbo'): continue
    for _e in _evs:
        if _e['dur']<=0.5: continue
        nm2=[]
        for _m in _e['m']:
            if _m%12 not in _cs(_e['q']) and _m%12 not in _lead_pc(_e['q']):
                ct=pcs_at(_e['q']); c=[x for x in range(_m-3,_m+4) if x%12 in ct]
                n=min(c,key=lambda x:abs(x-_m)); FIXES.append((_nm,_e['q'],_m,n)); _m=n
            nm2.append(_m)
        if sorted(set(nm2))!=sorted(_e['m']): _e['pname']=None
        _e['m']=sorted(set(nm2))
# =====================================================================================
# BANCA VIRTUAL — correções da 1ª rodada (nenhuma mexe em melodia, harmonia, estrutura, andamento ou tons)
BANCA_FIX=[]
# Clarinete c.36: Lá♭5 -> Lá♭4 (evita salto de 9ª menor descendente sem respiro)
for e in S('Cl'):
    if abs(e['q']-Q(36,4))<1e-6 and e['m']==[80]: e['m']=[68]; e['pname']=None; BANCA_FIX.append(('Cl',36,'Lá♭5→Lá♭4 (salto de 9ª eliminado)'))
# Oboé: contracanto próprio em 114–125 (antes dobrava a melodia: 76 % dos ataques em dobra)
clear('Ob',114,125); florid('Ob',114,125,64,79,dyn='mf',txt='contracanto',style='lyric',busy=4,seed=2)
hl('Ob',114,125,'contracanto lírico próprio (banca: menos dobra da melodia)'); BANCA_FIX.append(('Ob','114–125','contracanto próprio no lugar da dobra da melodia'))
# Pratos: ataque logo antes/depois de rulo de prato suspenso (<2,5 s) passa a ser no próprio prato suspenso
from grid import BARS as _B
def _sec(q):
    b=min(int(q//4),147); return _B[b]+(_B[b+1]-_B[b])*((q%4)/4)
_rolls=[e for e in S('Prat') if e.get('trem')]
for e in S('Prat'):
    if e.get('txt')=='pratos a2':
        near=[r for r in _rolls if (0<=_sec(e['q'])-_sec(r['q']+r['dur'])<2.5) or (0<=_sec(r['q'])-_sec(e['q']+e['dur'])<2.5)]
        if near:
            e['txt']='prato susp.: ataque com baqueta dura'; BANCA_FIX.append(('Prat',int(e['q']//4)+1,'ataque no prato suspenso (sem troca para o par a2)'))
# Fagote: refaz as dobras do contracanto dos vc. com escolha de oitava contínua (sem saltos > 8ª)
for b0,b1,dy in ((46,53,'mf'),(101,109,'mf'),(126,132,'f')):
    clear('Fg',b0,b1); copy_shift('Vc','Fg',b0,b1,-12,40,60,dyn=dy,txt='com os vc.')
BANCA_FIX.append(('Fg','46–53/101–109/126–132','oitava contínua na dobra dos violoncelos'))
# Respiração dos sopros/metais: no andamento real, abre colcheia de respiro a cada ~7–8 s de som contínuo
def _norm(evs):
    evs=sorted(evs,key=lambda e:e['q']); out=[]
    for e in evs:
        if out and abs(out[-1]['q']-e['q'])<1e-6:
            o=out[-1]
            if abs(o['dur']-e['dur'])<1e-6:
                o['m']=sorted(set(o['m'])|set(e['m']))
                for k,v in e.items():
                    if v and not o.get(k): o[k]=v
                continue
            if e['dur']<o['dur']: continue
            out[-1]=e; continue
        if out and out[-1]['q']+out[-1]['dur']>e['q']+1e-6: out[-1]['dur']=e['q']-out[-1]['q']
        out.append(e)
    return [e for e in out if e['dur']>1e-6]
LIMB={'Fl':7.5,'Ob':7,'Cl':8,'ASx':7.5,'Fg':7.5,'Hn12':7,'Hn34':7,'Tpt':7,'Tbn':7,'Tba':6}
NBREATH={}
for nmx,lim in LIMB.items():
    evs=_norm(S(nmx)); start=None; end=None; nb=0
    for i,e in enumerate(evs):
        if start is None or e['q']-end>=0.5-1e-6: start=e['q']
        end=e['q']+e['dur']
        nxt=evs[i+1] if i+1<len(evs) else None
        contig=nxt is not None and nxt['q']-end<0.5-1e-6
        el=_sec(end)-_sec(start)
        if contig and el>lim:
            if e['dur']>=1:
                e['dur']-=0.5; nb+=1; start=None; end=e['q']+e['dur']
            elif e['dur']>=0.75 or (e['dur']>=0.5 and el>lim*1.3):
                cut=0.5 if e['dur']>=1 else (0.25 if e['dur']<0.75 else 0.25)
                if nxt['q']-(e['q']+e['dur']-cut)>=0.5-1e-6 or True:
                    # garante pausa >= 1/2 tempo: corta a nota e, se preciso, adia nada (só encurta)
                    e['dur']-=cut; nb+=1
                    if nxt['q']-(e['q']+e['dur'])>=0.5-1e-6: start=None
                    end=e['q']+e['dur']
    S(nmx)[:]=evs; NBREATH[nmx]=nb
BANCA_FIX.append(('sopros/metais','todo o arranjo','respirações inseridas: '+', '.join(f'{k} {v}' for k,v in NBREATH.items())))
# Trombones (banca r1→r2): vozes superiores não ficam nas posições 6/7 (Fá2, Mi2, Si2) -> sobem 8ª (posições curtas)
for e in S('Tbn'):
    if len(e['m'])>1:
        lo_=e['m'][0]; up=[m+12 if m in (40,41,47) and m+12 not in e['m'] and m+12<=67 else m for m in e['m'][1:]]
        new=sorted(set([lo_]+up))
        if new!=e['m']: e['m']=new; e['pname']=None; BANCA_FIX.append(('Tbn',int(e['q']//4)+1,'voz superior em posição longa sobe 8ª'))
