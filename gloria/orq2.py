# v2 — orquestração detalhada: trompas melódicas e em destaque, perguntas e respostas entre naipes,
# contracantos rítmicos, dinâmicas guiadas pela energia medida na gravação (RMS por compasso).
from build_score import *
from music21 import pitch as _p
FEAT=[]          # destaques de trompa (relatório)
def feat(b0,b1,desc): FEAT.append((b0,b1,desc))
# ---------- tonalidade local (para notas de passagem) ----------
def scale_at(q):
    b=int(q//4)+1
    if b<=35: t=7          # Sol maior
    elif b<=37: t=3        # Mi♭ maior (ponte)
    else: t=4              # Mi maior
    return [(t+i)%12 for i in (0,2,4,5,7,9,11)]
# ---------- frase escrita à mão (altura de CONCERTO) ----------
ART={'>':'acc','.':'stacc','-':'ten','^':'marc'}
def ph(name,bar,beat,spec,dyn=None,txt=None,slur=False,hair=None):
    q=Q(bar,beat); first=True; evs=[]
    for tok in spec.split():
        parts=tok.split(':')
        if parts[0]=='r': q+=float(parts[1]); continue
        p,d=parts[0],float(parts[1]); a=ART.get(parts[2]) if len(parts)>2 else None
        ms=[_p.Pitch(x).midi for x in p.split('+')]
        e=dict(q=q,dur=d,m=sorted(ms),art=a,pname=p if '+' not in p else None)
        if first: e['dyn']=dyn; e['txt']=txt; first=False
        S(name).append(e); evs.append(e); q+=d
    if slur and len(evs)>1: evs[0]['slur_start']=True; evs[-1]['slur_end']=True
    if hair and evs: evs[0]['hair']=hair
    return evs
# ---------- contracanto rítmico (complementar à melodia) ----------
def lead_onsets(q0,q1): return [e for e in LEAD if q0<=e['q']<q1]
def counter(name,b0,b1,lo,hi,dyn=None,txt=None,start=None,art_long='ten'):
    prev=start; first=True
    for q in halves(b0,b1):
        r,qq,bp=chord_at(q); iv=QUAL[qq]
        guides=[(r+iv[1])%12,(r+iv[-1])%12,(r+iv[2])%12]
        cands=[m for m in range(lo,hi+1) if m%12 in guides]
        if not cands: continue
        cur=min(cands,key=lambda x:abs(x-(prev if prev else (lo+hi)//2)))
        busy=len(lead_onsets(q,q+2))
        o=dict(dyn=dyn,txt=txt) if first else {}
        if busy>=3:                      # melodia ativa -> nota longa
            add(name,q,2,[cur],art=art_long,**o)
            prev=cur
        else:                            # melodia parada -> o contracanto anda (semínima + 2 colcheias + semínima)
            nq=q+2; r2,qq2,bp2=chord_at(min(nq,Q(NBAR,3))); iv2=QUAL[qq2]
            g2=[(r2+i)%12 for i in iv2]
            tg=[m for m in range(lo,hi+1) if m%12 in g2]
            # direção contrária à melodia
            le=lead_onsets(q-2,q+2); dirn=-1 if (len(le)>=2 and le[-1]['midi']>le[0]['midi']) else 1
            tgt=min(tg,key=lambda x:abs(x-(cur+dirn*3)))
            sc=scale_at(q)
            step=1 if tgt>cur else -1
            path=[cur]; m=cur
            while m!=tgt and len(path)<4:
                m+=step
                while m%12 not in sc: m+=step
                path.append(m)
            if len(path)==1: path=[cur,cur]
            if len(path)==2: rh=[1,1]
            elif len(path)==3: rh=[1,0.5,0.5]
            else: rh=[0.5,0.5,0.5,0.5]; path=path[:4]
            t=q
            for k,(m,d) in enumerate(zip(path,rh)):
                add(name,t,d,[min(max(m,lo),hi)],**(o if k==0 else {})); t+=d
            prev=path[-1]
        first=False
# ---------- respostas nos “buracos” da melodia ----------
def gaps(b0,b1,minlen=1.5):
    q0,q1=Q(b0),Q(b1+1); out=[]
    ev=[e for e in LEAD if q0-4<=e['q']<q1]
    for a,b in zip(ev,ev[1:]):
        end=a['q']+a['dur']
        # nota longa (>=2 tempos) também abre espaço para resposta a partir do 2º tempo dela
        if a['dur']>=2: end=a['q']+1
        g=b['q']-end
        if g>=minlen and q0<=end<q1: out.append((end,min(g,4)))
    return out
def answer(names,b0,b1,ranges,style='fanfare',dyn='mf',minlen=1.5,txt=None):
    k=0
    for st,g in gaps(b0,b1,minlen):
        st=round(st*2)/2; g=min(g,4) - 0.0
        nm=names[k%len(names)]; lo,hi=ranges[nm]; k+=1
        if g>=3: rh=[0.5,0.5,0.5,0.5,1] if style!='lyric' else [1,0.5,0.5,1]
        elif g>=2: rh=[0.5,0.5,1]
        elif g>=1.5: rh=[0.5,0.5,0.5]
        else: rh=[0.5,0.5]
        tot=sum(rh)
        if tot>g+1e-6: rh=rh[:-1]+[max(0.5,rh[-1]-(tot-g))]
        r,qq,bp=chord_at(st); pcs=[(r+i)%12 for i in QUAL[qq]]
        sc=scale_at(st)
        # começa em nota do acorde na região média e sobe por grau/arpejo
        c=[m for m in range(lo,hi-5) if m%12 in pcs]
        if not c: continue
        m=c[len(c)//2] if style!='low' else c[0]
        t=st; seq=[]
        for i,d in enumerate(rh):
            seq.append((t,d,m)); t+=d
            if style in('fanfare','low'):     # arpejo ascendente
                nx=[x for x in range(m+1,hi+1) if x%12 in pcs_at(min(t,Q(NBAR,3)))]
            else:                            # grau conjunto
                nx=[x for x in range(m+1,hi+1) if x%12 in sc]
            if nx: m=nx[0]
        last_pcs=pcs_at(seq[-1][0])
        lt,ld,lm=seq[-1]
        if lm%12 not in last_pcs:
            cc=[x for x in range(lo,hi+1) if x%12 in last_pcs]; lm=min(cc,key=lambda x:abs(x-lm)); seq[-1]=(lt,ld,lm)
        for i,(t,d,m) in enumerate(seq):
            a=('acc' if i==0 else ('stacc' if d<=0.5 and style in('fanfare','low') else None))
            e=dict(q=t,dur=d,m=[m],art=a)
            if i==0: e['dyn']=dyn; e['txt']=txt
            if style=='lyric' and i==0: e['slur_start']=True
            if style=='lyric' and i==len(seq)-1: e['slur_end']=True
            S(nm).append(e)
# ---------- utilidades de naipe ----------
QUART=[(0,1,None),(1,1,None),(2,1,None),(3,1,None)]
def crash(bar,dyn='f',beat=1,dur=2): note1('Prat',bar,beat,dur,[72],dyn=dyn,art='acc',txt='pratos a2')
def susroll(b0,b1,dyn='p',txt='prato susp., baq. macia'):
    add('Prat',Q(b0),Q(b1+1)-Q(b0),[72],trem=3,dyn=dyn,txt=txt)
def strings_pad(b0,b1,dyn,vn1=(66,83),vn2=(59,74),va=(52,64),cb=True,txt=None):
    pad('Vn1',b0,b1,*vn1,2,dyn=dyn,txt=txt); pad('Vn2',b0,b1,*vn2,2,dyn=dyn,txt=txt); pad('Va',b0,b1,*va,1,dyn=dyn,txt=txt)
    bassline('Vc',b0,b1,36,55,'half',dyn=dyn,txt=txt)
    if cb: bassline('Cb',b0,b1,28,43,'half',dyn=dyn,txt=txt)
def role_dbl(name,role,b0,b1,shift,lo,hi,dyn=None,only_solo=True,**o):
    first=True
    for e in EV[role]:
        if Q(b0)<=e['q']<Q(b1+1) and not e['x']:
            other='S' if role=='C' else 'C'
            if only_solo and any(abs(x['q']-e['q'])<1e-6 for x in EV[other]): continue
            m=e['midi']+shift
            while m<lo: m+=12
            while m>hi: m-=12
            add(name,e['q'],e['dur'],[m],dyn=dyn if first else None,**(o if first else {})); first=False
HN12=(53,72); HN34=(45,65)
RNG={'Tpt':(60,77),'Tbn':(45,65),'ASx':(56,74),'Hn12':HN12,'Hn34':HN34,'Fl':(72,91),'Ob':(64,84),'Cl':(55,79),'Fg':(40,60),'Vn1':(67,91),'Va':(50,69),'Vc':(45,64)}
def tutti(b0,b1,dyn='f',sax=False,glk=True,crashes=(),tpt_mel=False,hn_mel=True,answers=('Tpt','Tbn'),hn_txt=None):
    melody_dbl('Fl',b0,b1,12,74,93,dyn=dyn); melody_dbl('Ob',b0,b1,0,62,84,dyn=dyn)
    harm_line('Cl',b0,b1,55,79,dyn=dyn); bassline('Fg',b0,b1,36,55,'half',dyn=dyn)
    if hn_mel:
        melody_dbl('Hn12',b0,b1,-12,52,70,dyn=dyn,txt=hn_txt or 'a2, cantabile (melodia 8ª abaixo)')
    else:
        counter('Hn12',b0,b1,57,70,dyn=dyn,txt=hn_txt or 'a2, contracanto marcato',art_long='marc')
    pad('Hn34',b0,b1,47,64,2,dyn=dyn)
    if tpt_mel: melody_dbl('Tpt',b0,b1,0,62,77,dyn=dyn,txt='melodia')
    pad('Tbn',b0,b1,45,62,3,dyn='mf'); bassline('Tba',b0,b1,33,52,'half',dyn='mf')
    rng=dict(RNG)
    if sax: answers=tuple(answers)+('ASx',)
    if not tpt_mel:
        prev=None
        for b in range(b0,b1+1):
            v=voicing(pcs_at(Q(b)),62,76,3,prev); prev=v; add('Tpt',Q(b),1,v,art='acc',dyn='mf' if b==b0 else None)
    answer([a for a in answers if not (a=='Tpt' and tpt_mel)],b0,b1,rng,style='fanfare',dyn='mf',minlen=1.0)
    if sax: guide('ASx',b0,b1,56,72,dyn='mp',moving=True,txt='(adição) sustentação')
    timp(b0,b1,'drive',dyn=dyn)
    perc('Guiz',b0,b1,QUART,dyn='mf'); perc('Bumbo',b0,b1,[(0,1,None),(2,1,None)],dyn='mf')
    for c in crashes: crash(c,dyn=dyn)
    if glk: melody_dbl('Glk',b0,b1,24,79,103,dyn='mf')
    arp('HpR',b0,b1,64,88,pat=(0,1,2,3),sub=0.5,dyn=dyn); bassline('HpL',b0,b1,36,55,'half',dyn=dyn)
    rhythm_chords('PnR',b0,b1,60,79,3,pattern=((0,1.5),(1.5,0.5)),dyn=dyn); bassline('PnL',b0,b1,31,55,'half',dyn=dyn,octave_dbl=True)
    melody_dbl('Vn1',b0,b1,12,67,96,dyn=dyn); offbeat('Vn2',b0,b1,57,74,2,dyn='mf'); offbeat('Va',b0,b1,50,67,2,dyn='mf')
    bassline('Vc',b0,b1,36,55,'drive',dyn=dyn); bassline('Cb',b0,b1,28,48,'half',dyn=dyn)

# ===================== INTRODUÇÃO 1–10 (narração) =====================
arp('CelR',1,10,72,91,pat=(0,1,2,3,3,2,1,0),sub=0.5,dyn='p')
bassline('HpL',1,10,36,55,'half',dyn='p'); arp('HpR',1,10,60,79,pat=(0,1,2,3),sub=1,dyn='p')
strings_pad(1,10,'pp',txt='con sord.')
guide('Fl',1,4,69,84,dyn='pp'); sparkle('Glk',1,10,79,100,2,dyn='p')
# Trompas 1–2: SOLI (uníssono -> terças)
ph('Hn12',5,1,"D4:1 G4:1 A4:1 B4:1 B4:2:- A4:1 G4:1 F#4:1.5 G4:0.5 E4:2:- E4:1 C#4:1 E4:1 G4:1",dyn='p',txt='SOLI a2, dolce, cantabile',slur=True)
ph('Hn12',9,1,"B4+G4:2 C5+A4:2 A4+E4:2:- A4+F#4:2 A4+F#4:4",slur=True,txt='div. em terças')
feat(5,11,'Soli das trompas 1–2: uníssono (cc. 5–8) abrindo em terças (cc. 9–11), dolce, na introdução com narração')
guide('Cl',7,10,55,70,dyn='pp')
timp(10,10,'roll',dyn='pp',txt='cresc.'); susroll(10,10,'pp')
# ===================== A 11–20 coral suave =====================
arp('PnR',11,20,60,79,pat=(0,1,2,3,2,1,2,1),sub=0.5,dyn='mp'); bassline('PnL',11,20,36,55,'half',dyn='mp')
arp('HpR',11,20,67,86,pat=(0,1,2,3),sub=1,dyn='mp')
melody_dbl('CelR',11,20,12,72,96,dyn='p')
strings_pad(11,18,'p',vn1=(62,79),vn2=(57,72),txt='senza sord.')
counter('Fl',12,18,69,84,dyn='p',txt='contracanto'); harm_line('Cl',13,18,55,77,dyn='p'); bassline('Fg',16,18,36,55,'half',dyn='p')
sparkle('Glk',11,20,79,100,4,dyn='p')
# ponte instrumental 19–21: SOLI a 4 das trompas (gravação: c. 19–21 forte, sem voz)
ph('Hn12',19,3,"D4:0.5:> G4:0.5 A4:1:- B4:1.5:> A4:0.5 G4:1 D4:1 G4:1:> B4:1 A4:2:-",dyn='f',txt='SOLI a2, nobile',slur=False)
ph('Hn34',19,3,"D3+A3:2:- G3+D4:4 G3+D4:2 D3+A3:2:-",dyn='mf')
feat(19,21,'Soli a 4 das trompas (Tpa. 1–2 melodia, 3–4 harmonia) na ponte instrumental antes da Estrofe 1')
strings_pad(19,20,'mf'); timp(20,20,'hits',dyn='mf'); bassline('Fg',19,20,36,55,'half',dyn='mf')
pad('Tbn',20,20,45,62,3,dyn='mp'); bassline('Tba',20,20,33,52,'half',dyn='mp')
# ===================== B 21–28 Estrofe 1 (solista) =====================
arp('PnR',21,28,60,76,pat=(0,2,1,3),sub=0.5,dyn='mp'); bassline('PnL',21,28,36,52,'drive',dyn='mp')
bassline('Vc',21,28,36,52,'pizz',dyn='mp',txt='pizz.'); bassline('Cb',21,28,28,43,'pizz',dyn='mp',txt='pizz.')
pad('Va',21,28,52,64,1,dyn='p'); pad('Vn2',21,28,57,72,2,dyn='p'); pad('Vn1',25,28,67,81,2,dyn='p')
counter('Cl',21,24,55,72,dyn='p',txt='contracanto rítmico')
counter('Hn12',25,28,57,70,dyn='mp',txt='1. solo, espressivo — contracanto')
feat(25,28,'Contracanto rítmico da trompa 1 (Estrofe 1, versos 3–4)')
answer(['Fl'],21,28,RNG,style='lyric',dyn='p')
arp('HpR',21,28,62,81,pat=(0,1,2,3),sub=1,dyn='mp'); sparkle('Glk',21,28,79,100,4,dyn='p')
perc('Guiz',25,28,[(1,1,None),(3,1,None)],dyn='p')
# ===================== C 29–35 coral resposta =====================
melody_dbl('Fl',29,35,12,74,93,dyn='f'); melody_dbl('Ob',29,35,0,62,84,dyn='f'); harm_line('Cl',29,35,55,79,dyn='mf'); bassline('Fg',29,35,36,55,'half',dyn='mf')
counter('Hn12',29,35,57,70,dyn='mf',txt='a2, contracanto marcato',art_long='marc'); pad('Hn34',29,35,47,64,2,dyn='mf')
feat(29,35,'Contracanto rítmico das trompas 1–2 sob “Nasceu! Nasceu!”')
answer(['Tpt','Tbn'],29,35,RNG,style='fanfare',dyn='mf')
pad('Tbn',31,35,45,62,3,dyn='mp'); bassline('Tba',31,35,33,52,'half',dyn='mp')
timp(29,35,'hits',dyn='mf'); perc('Guiz',29,35,QUART,dyn='mf'); crash(29,'mf'); perc('Bumbo',29,35,[(0,1,None)],dyn='mf')
sparkle('Glk',29,35,79,100,2,dyn='mf')
melody_dbl('Vn1',29,35,12,67,96,dyn='f'); melody_dbl('Vn2',29,35,0,55,84,dyn='f'); offbeat('Va',29,35,52,67,2,dyn='mf')
bassline('Vc',29,35,36,55,'drive',dyn='f',txt='arco'); bassline('Cb',29,35,28,43,'half',dyn='f',txt='arco')
rhythm_chords('PnR',29,35,60,76,3,dyn='mf'); bassline('PnL',29,35,31,55,'half',dyn='mf',octave_dbl=True)
arp('HpR',29,35,60,86,pat=(0,1,2,3),sub=0.5,dyn='mf'); bassline('HpL',29,35,36,55,'half',dyn='mf')
# ===================== D 36–37 PONTE de modulação (Mi♭ maior -> Mi maior) — forte na gravação =====================
ph('Hn12',36,1,"Bb3:0.75:> Eb4:0.25 G4:1:- Ab4:1.5:> C5:0.5 Bb4:1:> Ab4:0.5 G4:0.5 G4:1.5:- Bb4:0.5",dyn='ff',txt='a2 — CHAMADA HEROICA')
ph('Hn34',36,1,"G3+Bb3:0.75:> G3+Bb3:0.25 Bb3+Eb4:1 C4+Eb4:2:> G3+Db4:2:- G3+D4:2:-",dyn='ff',txt='a2')
ph('Hn12',38,1,"B4:2:> r:2",dyn='f'); ph('Hn34',38,1,"G#3+E4:2:> r:2")
feat(36,38,'Chamada heroica a 4 na modulação (Mi♭ maior, cc. 36–37) caindo em Mi maior no c. 38')
ph('Tpt',36,3,"Ab4+C5+Eb5:1.5:> Ab4+C5+Eb5:0.5:. G4+Bb4+Db5:1.5:> G4+Bb4+D5:0.5:. r:2",dyn='f')
ph('Tbn',36,1,"Eb3+G3+Bb3:2:- Eb3+Ab3+C4:2:- Eb3+G3+Db4:2:- Eb3+G3+D4:2:-",dyn='f')
ph('Tba',36,1,"Eb2:4:- Eb2:4:-",dyn='f')
ph('Timp',36,1,"Bb2:4 Bb2:2 Bb2:1:> Bb2:1:>",dyn='f',txt='Si♭2 (re-afinar Si→Si♭)')
for st in range(len(S('Timp'))):
    e=S('Timp')[st]
    if Q(36)<=e['q']<Q(36,3)+0.1 and e['dur']==4: e['trem']=3
strings_pad(36,37,'f'); arp('HpR',36,37,60,84,pat=(0,1,2,3),sub=0.5,dyn='f'); bassline('HpL',36,37,36,55,'half',dyn='f')
arp('PnR',36,37,60,86,pat=(0,1,2,3),sub=0.5,dyn='f'); bassline('PnL',36,37,31,55,'half',dyn='f',octave_dbl=True)
melody_dbl('Fl',36,37,0,72,91); ph('Fl',36,1,"Eb5:0.5 G5:0.5 Bb5:0.5 Eb6:0.5 Ab5:0.5 C6:0.5 Eb6:1 Db6:0.5 Bb5:0.5 G5:0.5 Eb5:0.5 D5:0.5 G5:0.5 Bb5:1",dyn='f',slur=True)
ph('Cl',36,1,"Bb4:0.5 Eb5:0.5 G5:0.5 Bb5:0.5 C5:0.5 Eb5:0.5 Ab5:1 G4:0.5 Bb4:0.5 Db5:0.5 Bb4:0.5 G4:0.5 Bb4:0.5 D5:1",dyn='f',slur=True)
crash(36,'f'); susroll(37,37,'mf','prato susp., dim.')
# ===================== 38–45 narração + "Glória…" =====================
strings_pad(38,42,'p'); bassline('HpL',38,42,36,55,'half',dyn='p')
arp('CelR',38,42,76,93,pat=(0,1,2,3,3,2,1,0),sub=0.5,dyn='p'); arp('HpR',38,42,62,84,pat=(0,1,2,3),sub=1,dyn='p')
guide('Fl',38,42,69,84,dyn='pp'); sparkle('Glk',38,42,79,100,2,dyn='p')
pad('Hn34',39,42,47,62,2,dyn='pp')
strings_pad(43,44,'mp',txt='cresc.'); timp(44,44,'roll',dyn='p',txt='cresc.'); susroll(44,44,'p')
pad('Ob',43,44,64,81,2,dyn='mp'); pad('Cl',43,44,57,74,2,dyn='mp'); pad('Fl',43,44,74,88,2,dyn='mp'); bassline('Fg',43,44,36,55,'half',dyn='mp')
pad('Tbn',44,44,45,62,3,dyn='mp'); bassline('Tba',44,44,33,52,'half',dyn='mp')
arp('PnR',43,45,60,84,pat=(0,1,2,3),sub=0.5,dyn='mp'); bassline('PnL',43,45,31,55,'half',dyn='mp')
# c. 45 (forte na gravação): chamada para o refrão
ph('Hn12',45,1,"F#4:1.5:> E4:0.5 F#4:1:> B4:1:^",dyn='f',txt='a2')
ph('Hn34',45,1,"B3+E4:2:> B3+D#4:2:>",dyn='f')
ph('Tpt',45,1,"B4+E5:1:> B4+E5:0.5:. B4+E5:0.5:. B4+D#5:1:> B4+D#5+F#5:1:^",dyn='f')
ph('Tbn',45,1,"B2+F#3+B3:2:> B2+F#3+A3:2:>",dyn='f'); ph('Tba',45,1,"B1:4:>",dyn='f')
feat(45,45,'Chamada das trompas a 4 (com trompetes) para entrar no Refrão 1')
strings_pad(45,45,'f'); timp(45,45,'roll',dyn='mf',txt='cresc.'); susroll(45,45,'mf')
ph('Fl',45,1,"E5:1 F#5:1 A5:1 B5:1",dyn='f'); ph('Ob',45,1,"E5:2 D#5:2",dyn='f'); ph('Cl',45,1,"B4:2 A4:2",dyn='f'); bassline('Fg',45,45,36,55,'half',dyn='f')
# ===================== E 46–53 REFRÃO 1 =====================
tutti(46,53,'f',sax=True,crashes=(46,50))
feat(46,53,'Trompas 1–2 dobram a melodia do refrão (8ª abaixo), a2 cantabile')
# ===================== F 54–58 pergunta e resposta =====================
arp('PnR',54,58,60,79,pat=(0,1,2,3),sub=0.5,dyn='mf'); bassline('PnL',54,58,36,55,'half',dyn='mf')
pad('Vn1',54,58,64,81,2,dyn='mp'); pad('Vn2',54,58,57,72,2,dyn='mp'); pad('Va',54,58,52,64,1,dyn='mp')
bassline('Vc',54,58,36,55,'pizz',dyn='mf',txt='pizz.'); bassline('Cb',54,58,28,43,'pizz',dyn='mf',txt='pizz.')
role_dbl('Cl','S',53,57,0,55,79,dyn='mp',txt='pergunta (solista)'); role_dbl('Fl','S',53,57,12,72,91,dyn='p')
role_dbl('Tpt','C',54,58,0,62,77,dyn='mf',txt='resposta (coro)'); role_dbl('Hn12','C',54,58,-12,52,70,dyn='mf',txt='a2 — resposta (coro), 8ª abaixo')
role_dbl('Glk','C',54,58,24,79,103,dyn='mp')
feat(54,58,'Trompas 1–2 + trompetes respondem “Jesus!” ao coro (pergunta nas madeiras, resposta nos metais)')
arp('HpR',54,58,62,84,pat=(0,1,2,3),sub=1,dyn='mp'); susroll(58,58,'p')
pad('Hn34',57,58,47,62,2,dyn='mp'); pad('Tbn',57,58,45,60,3,dyn='mp')
# ===================== G 59–68 Estrofe 2 (Mi maior) =====================
arp('PnR',59,68,60,79,pat=(0,2,1,3),sub=0.5,dyn='mp'); bassline('PnL',59,68,36,52,'drive',dyn='mp')
perc('Guiz',59,68,[(1,1,None),(3,1,None)],dyn='p')
bassline('Vc',59,68,36,55,'half',dyn='mp',txt='arco'); bassline('Cb',59,68,28,43,'half',dyn='p',txt='arco')
pad('Va',59,68,52,64,1,dyn='p'); pad('Vn2',59,68,57,72,2,dyn='p'); guide('Vn1',63,68,67,84,dyn='mp',moving=True)
counter('Hn12',59,66,56,70,dyn='mp',txt='1. SOLO, espressivo — contracanto')
feat(59,66,'Solo da trompa 1: contracanto expressivo sob a Estrofe 2')
answer(['Fl','Ob','Cl'],59,68,RNG,style='lyric',dyn='p')
arp('HpR',59,68,62,81,pat=(0,1,2,3),sub=1,dyn='mp'); arp('CelR',59,62,76,93,pat=(0,1,2,3),sub=1,dyn='p')
ph('Hn12',67,1,"B3+E4:1:> B3+E4:0.5 C#4+F#4:0.5 D#4+F#4:1:- E4+G#4:1:- B3+E4:2:> C#4+F#4:2",dyn='mf',txt='a2, cresc.')
ph('Hn34',67,1,"E3+B3:4:- E3+B3:4",dyn='mf'); strings_pad(67,68,'mf'); timp(67,68,'roll',dyn='mp',txt='cresc.')
pad('Tbn',67,68,45,62,3,dyn='mp'); bassline('Tba',67,68,33,52,'half',dyn='mp')
# ===================== H 69–74 coro forte =====================
tutti(69,74,'f',sax=False,glk=False,crashes=(69,),hn_mel=False)
sparkle('Glk',69,74,79,100,1,dyn='mf')
feat(69,72,'Contracanto marcato das trompas 1–2 sob “O Rei nasceu!”')
for nm in ('Hn12','Hn34'):
    S(nm)[:]=[e for e in S(nm) if not (Q(73)<=e['q']<Q(75))]
ph('Hn12',73,1,"F#4:0.75:> F#4:0.25 B4:1:^ A4:0.5 G#4:0.5 F#4:1:- D#4:1:> F#4:1 B4:2:^",dyn='ff',txt='a2 — CHAMADA')
ph('Hn34',73,1,"B3+D#4:2:> B3+D#4:2 F#3+B3:2:> F#3+B3:2:-",dyn='ff')
feat(73,74,'Chamada heroica a 4 das trompas no fim do coro forte (sobre Si, dominante)')
timp(74,74,'roll',dyn='f',txt='dim.')
# ===================== I 75–83 INTERLÚDIO: só cordas suaves (narração) =====================
pad('Vn1',75,81,66,83,2,dyn='pp',txt='con sord., dolce'); pad('Vn2',75,81,59,74,2,dyn='pp',txt='con sord.'); pad('Va',75,81,52,64,1,dyn='pp',txt='con sord.')
bassline('Vc',75,81,36,55,'half',dyn='pp'); bassline('Cb',79,81,28,43,'half',dyn='pp')
# c. 82: quase silêncio na gravação (−44 dB) -> pausa geral; c. 83 reentrada crescendo
strings_pad(83,83,'mp',txt='senza sord., cresc.'); timp(83,83,'roll',dyn='p',txt='cresc.'); susroll(83,83,'p')
# ===================== J 84–92 PONTE "Se existe…" (forte na gravação) =====================
arp('PnR',84,92,60,79,pat=(0,1,2,3),sub=0.5,dyn='mf'); bassline('PnL',84,92,36,55,'half',dyn='mf')
pad('Vn1',84,92,64,81,2,dyn='mf'); pad('Vn2',84,92,59,72,1,dyn='mf'); pad('Va',84,92,52,64,1,dyn='mf')
bassline('Vc',84,92,36,55,'drive',dyn='mf'); bassline('Cb',84,92,28,43,'half',dyn='mf')
role_dbl('Fl','S',84,92,12,72,91,dyn='mp',txt='com a solista'); role_dbl('Cl','S',84,92,0,55,79,dyn='mp')
role_dbl('Hn12','C',87,92,0,55,70,dyn='mf',txt='a2 — com o coro (resposta)')
role_dbl('Tbn','C',87,92,-12,45,62,dyn='mp',txt='resposta')
counter('Hn34',84,86,47,62,dyn='mp',txt='contracanto')
feat(87,92,'Trompas 1–2 dobram as respostas do coro (“Ele traz amor!”, “Ele é a luz!”), em uníssono com o coro')
arp('HpR',84,92,62,84,pat=(0,1,2,3),sub=1,dyn='mf'); perc('Guiz',84,92,[(1,1,None),(3,1,None)],dyn='mp'); timp(84,92,'hits',dyn='mp')
pad('Tpt',89,89,62,74,2,dyn='mp'); bassline('Tba',89,92,33,52,'half',dyn='mp')
# ===================== K 93–100 PRÉ-REFRÃO =====================
melody_dbl('Fl',93,98,12,74,93,dyn='mf'); melody_dbl('Ob',93,98,0,62,84,dyn='mf'); harm_line('Cl',93,98,55,79,dyn='mf'); bassline('Fg',93,100,36,55,'half',dyn='mf')
counter('Hn12',93,98,57,70,dyn='mf',txt='a2, contracanto'); pad('Hn34',93,98,47,64,2,dyn='mf')
answer(['Tpt','Tbn'],93,98,RNG,style='fanfare',dyn='mf')
pad('Tbn',95,98,45,62,3,dyn='mp'); bassline('Tba',95,100,33,52,'half',dyn='mp')
ph('Hn12',99,1,"E4:1:> F#4:1 B4:2:^ B4:1:> A4:0.5 B4:0.5 A4:1:> F#4:1:^",dyn='f',txt='a2 — CHAMADA, cresc.')
ph('Hn34',99,1,"B3+E4:4:- B3+E4:2 A3+D#4:2:>",dyn='f')
ph('Tpt',99,3,"B4:0.5:. B4:0.5:. E5:1:> B4:0.5:. B4:0.5:. E5:1:> D#5:0.5 E5:0.5 F#5:1:^",dyn='f',txt='cresc.')
ph('Tbn',99,1,"B2+E3+F#3:4:- B2+D#3+A3:4:>",dyn='f')
feat(99,100,'Chamada heroica das trompas (a 4, com trompetes) para o Refrão final')
timp(93,98,'hits',dyn='mf'); timp(99,100,'roll',dyn='mf',txt='cresc.'); susroll(100,100,'mf')
perc('Bumbo',93,98,[(0,1,None)],dyn='mf'); perc('Guiz',93,100,QUART,dyn='mf')
rhythm_chords('PnR',93,100,60,79,3,dyn='mf'); bassline('PnL',93,100,31,55,'half',dyn='mf',octave_dbl=True)
arp('HpR',93,100,62,86,pat=(0,1,2,3),sub=0.5,dyn='mf'); bassline('HpL',93,100,36,55,'half',dyn='mf'); sparkle('Glk',93,100,79,100,2,dyn='mf')
melody_dbl('Vn1',93,100,12,67,96,dyn='mf'); offbeat('Vn2',93,100,57,74,2,dyn='mf'); offbeat('Va',93,100,50,67,2,dyn='mf')
bassline('Vc',93,100,36,55,'drive',dyn='mf'); bassline('Cb',93,100,28,48,'half',dyn='mf')
ph('Fl',99,1,"B5:2 A5:2 B5:2 A5:2",dyn='f'); ph('Ob',99,1,"E5:4 D#5:4",dyn='f'); ph('Cl',99,1,"B4:4 A4:4",dyn='f')
# ===================== L 101–109 REFRÃO FINAL =====================
tutti(101,109,'mf',sax=True,crashes=(101,105),tpt_mel=True)
feat(101,109,'Trompas 1–2 dobram a melodia do refrão final (8ª abaixo) com os trompetes na altura real')
# ===================== M 110–125 coro ritmado / "Para nos dar…" =====================
tutti(110,113,'f',sax=False,glk=False,crashes=(110,),hn_mel=False)
melody_dbl('Fl',114,125,12,74,93,dyn='mf'); melody_dbl('Ob',114,125,0,62,84,dyn='mf'); harm_line('Cl',114,125,55,79,dyn='mf'); bassline('Fg',114,125,36,55,'half',dyn='mf')
counter('Hn12',114,123,57,70,dyn='mf',txt='a2, contracanto'); pad('Hn34',114,125,47,64,2,dyn='mp')
feat(114,123,'Contracanto rítmico das trompas 1–2 sob “Ele nasceu / Para nos dar…”')
answer(['Tpt','Tbn'],114,125,RNG,style='fanfare',dyn='mf')
pad('Tbn',120,125,45,62,3,dyn='mp'); bassline('Tba',120,125,33,52,'half',dyn='mp')
ph('Hn12',124,1,"E4:1:> F#4:1 B4:2:- A4:2:> D#4:1 F#4:1",dyn='f',txt='a2, cresc.')
timp(114,123,'hits',dyn='mf'); timp(124,125,'roll',dyn='f',txt='cresc.'); susroll(125,125,'mf')
perc('Guiz',114,125,QUART,dyn='mf'); perc('Bumbo',114,123,[(0,1,None)],dyn='mp')
rhythm_chords('PnR',114,125,60,79,3,dyn='mf'); bassline('PnL',114,125,31,55,'half',dyn='mf',octave_dbl=True)
arp('HpR',114,125,62,86,pat=(0,1,2,3),sub=0.5,dyn='mf'); bassline('HpL',114,125,36,55,'half',dyn='mf'); sparkle('Glk',114,125,79,100,2,dyn='mf')
melody_dbl('Vn1',114,125,12,67,96,dyn='f'); offbeat('Vn2',114,125,57,74,2,dyn='mf'); offbeat('Va',114,125,50,67,2,dyn='mf')
bassline('Vc',114,125,36,55,'drive',dyn='f'); bassline('Cb',114,125,28,48,'half',dyn='f')
# ===================== N 126–133 FINAL (com sax) =====================
tutti(126,132,'ff',sax=True,crashes=(126,130),tpt_mel=True,hn_mel=False)
feat(126,132,'Contracanto marcato das trompas 1–2 no Final (“Jesus nasceu! O Rei dos reis”)')
for nm in ('Hn12','Hn34','Tpt'):
    S(nm)[:]=[e for e in S(nm) if not (Q(133)<=e['q']<Q(134))]
ph('Hn12',133,1,"F#4:0.5:> F#4:0.5:. B4:1:^ A4:1:> D#4:0.5 F#4:0.5",dyn='ff',txt='a2 — CHAMADA')
ph('Hn34',133,1,"B3+D#4:2:> A3+D#4:2:>",dyn='ff')
ph('Tpt',133,1,"B4+D#5:0.5:> B4+D#5:0.5:. B4+F#5:1:^ A4+D#5:1:> A4+D#5:1:>",dyn='ff')
feat(133,133,'Chamada heroica a 4 das trompas (com trompetes) para “Glória a Deus”')
tutti(133,133,'ff',sax=True,hn_mel=False) if False else None
melody_dbl('Fl',133,133,12,74,93,dyn='ff'); melody_dbl('Ob',133,133,0,62,84); bassline('Fg',133,133,36,55,'half')
pad('Tbn',133,133,45,62,3,dyn='ff'); bassline('Tba',133,133,33,52,'half',dyn='ff'); timp(133,133,'roll',dyn='ff')
strings_pad(133,133,'ff'); rhythm_chords('PnR',133,133,60,79,3,dyn='ff'); bassline('PnL',133,133,31,55,'half',octave_dbl=True)
guide('ASx',133,133,56,72,moving=True)
# ===================== O 134–141 “Glória a Deus nas alturas” =====================
melody_dbl('Fl',134,138,12,74,93,dyn='ff'); melody_dbl('Ob',134,138,0,62,84,dyn='ff'); pad('Cl',134,138,57,77,2,dyn='ff'); bassline('Fg',134,138,36,55,'half',dyn='ff')
guide('ASx',134,138,56,72,dyn='f',moving=True,txt='(adição)')
counter('Hn12',134,138,57,72,dyn='ff',txt='a2, contracanto heroico',art_long='marc'); pad('Hn34',134,138,47,64,2,dyn='ff')
feat(134,138,'Contracanto heroico das trompas 1–2 (ff) sob “Glória a Deus nas alturas!”')
melody_dbl('Tpt',134,138,0,62,77,dyn='ff',txt='melodia')
pad('Tbn',134,138,45,62,3,dyn='ff'); bassline('Tba',134,138,33,52,'half',dyn='ff')
timp(134,138,'hits',dyn='ff'); crash(134,'ff'); perc('Bumbo',134,138,[(0,1,None)],dyn='f'); perc('Guiz',134,138,QUART,dyn='f')
note1('Camp',134,1,2,[64],dyn='f'); note1('Camp',136,1,2,[64])
arp('HpR',134,138,64,88,pat=(0,1,2,3),sub=0.5,dyn='ff'); bassline('HpL',134,138,36,55,'half',dyn='ff')
pad('PnR',134,138,60,84,4,dyn='ff'); bassline('PnL',134,138,31,55,'half',dyn='ff',octave_dbl=True)
melody_dbl('Vn1',134,138,12,67,98,dyn='ff'); pad('Vn2',134,138,62,79,2,dyn='ff'); pad('Va',134,138,52,67,2,dyn='ff')
bassline('Vc',134,138,36,55,'half',dyn='ff'); bassline('Cb',134,138,28,48,'half',dyn='ff')
# 139–141: a gravação cai muito (−13 a −19 dB): textura reduzida, piano/cordas p, rit.
strings_pad(139,141,'p',txt='subito p'); arp('PnR',139,141,60,79,pat=(0,1,2,3),sub=1,dyn='p'); bassline('PnL',139,141,36,55,'half',dyn='p')
arp('HpR',139,141,62,84,pat=(0,1,2,3),sub=1,dyn='p'); pad('Hn34',139,141,47,62,2,dyn='pp')
ph('Hn12',139,1,"B3+E4:2:- B3+D#4:2 G#3+E4:4:- A3+E4:2 A3+D#4:2:-",dyn='p',txt='a2, dolce')
# ===================== P 142–148 CODA "Feliz Natal… Jesus nasceu…" =====================
arp('CelR',142,144,76,93,pat=(0,1,2,3,3,2,1,0),sub=0.5,dyn='p'); arp('HpR',142,144,62,84,pat=(0,1,2,3),sub=1,dyn='p'); bassline('HpL',142,144,36,55,'half',dyn='p')
strings_pad(142,143,'pp'); guide('Fl',142,143,69,84,dyn='pp')
note1('Camp',142,1,2,[64],dyn='mp',txt='l.v.'); sparkle('Glk',142,144,79,100,2,dyn='p')
# 144: crescendo; 145–147: tutti forte (a gravação volta a −2 dB com baixo pleno); 148: acorde final
strings_pad(144,144,'mf',txt='cresc.'); timp(144,144,'roll',dyn='mp',txt='cresc.'); susroll(144,144,'mp')
ph('Hn12',144,1,"F#4:1:> B4:1 A4:1:- F#4:1:-",dyn='f',txt='a2 — CHAMADA FINAL')
ph('Hn12',145,1,"G#4:2:> B4:2:^ B4:4:- B4:2:> G#4:2:-",dyn='ff')
ph('Hn34',144,1,"B3+D#4:2 A3+D#4:2:> E3+B3:4:> E3+B3:4:- E3+B3:4:-",dyn='f')
feat(144,148,'Chamada heroica final das trompas a 4 (cresc. no c. 144, ff nos cc. 145–147, acorde final no 148)')
ph('Tpt',145,1,"G#4+B4+E5:2:> G#4+B4+E5:2:- F#4+B4+E5:4:- G#4+B4+E5:4:-",dyn='f')
ph('Tbn',145,1,"E3+B3+E4:4:- E3+B3+E4:4:- E3+G#3+E4:4:-",dyn='f'); ph('Tba',145,1,"E2:4 E2:4 E2:4",dyn='f')
ph('ASx',145,1,"G#4:4:- F#4:4:- G#4:4:-",dyn='mf',txt='(adição)')
strings_pad(145,147,'f'); melody_dbl('Vn1',145,147,12,67,96,dyn='f')
melody_dbl('Fl',145,147,12,74,93,dyn='f'); melody_dbl('Ob',145,147,0,62,84,dyn='f'); pad('Cl',145,147,57,77,2,dyn='f'); bassline('Fg',145,147,36,55,'half',dyn='f')
timp(145,147,'roll',dyn='f'); crash(145,'f'); note1('Camp',145,1,2,[64],dyn='f')
pad('PnR',145,147,60,84,4,dyn='f'); bassline('PnL',145,147,31,55,'half',dyn='f',octave_dbl=True)
arp('HpR',145,147,64,88,pat=(0,1,2,3),sub=0.5,dyn='f'); bassline('HpL',145,147,36,55,'half',dyn='f')
FINAL={'Fl':(76,88,2),'Ob':(64,76,2),'Cl':(56,71,2),'Fg':(40,52,2),'Hn12':(56,71,2),'Hn34':(47,64,2),'Tbn':(40,59,3),'Tpt':(64,76,3),'ASx':(56,68,1),
       'Vn1':(68,88,2),'Vn2':(59,76,2),'Va':(52,64,1),'PnR':(64,83,4),'HpR':(64,88,4),'CelR':(76,92,3)}
for nm,(lo,hi,n) in FINAL.items(): add(nm,Q(148),4,voicing([4,8,11],lo,hi,n),dyn='mf' if nm not in ('Vn1','Vn2','Va') else None,ferm=True)
for nm,lo,hi in (('Vc',36,52),('Cb',28,43),('PnL',28,52),('HpL',28,52),('Tba',40,52)): add(nm,Q(148),4,[m for m in range(lo,hi+1) if m%12==4][:2 if nm in('PnL','HpL') else 1],ferm=True)
note1('Camp',148,1,4,[64],dyn='mf',ferm=True,txt='l.v.'); note1('Glk',148,1,1,[88],dyn='mf'); add('Timp',Q(148),4,[40],trem=3,dyn='mf',ferm=True,txt='dim.')
