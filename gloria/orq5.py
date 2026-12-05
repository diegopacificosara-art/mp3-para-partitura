# Orquestração "Cantata de Natal 2026" — evolução da orquestração aprovada na banca (v3).
# Melodia, letra, harmonia, estrutura, andamento e tonalidades: INALTERADOS (comprovado por diff).
# Camadas novas: solo de trompa na abertura, solo de flauta no interlúdio, entrada grandiosa do coro (c. 29–35),
# diálogo solista/coral/orquestra, figuração rica (16as, fusas, tercinas, síncopes), convenções e cortes do áudio.
# Orquestração "Cantata de Natal 2026" — passo de FIDELIDADE ao áudio (pedido da autora).
# Parte da orquestração aprovada (orq4) e: (a) corrige o ritmo da melodia em c. 138–141 e 143–145 conforme o áudio;
# (b) retira as camadas inventadas da introdução e do trecho pós-coro (solo de trompa, solo de flauta, ecos, respostas,
#     celesta/harpa/glockenspiel, figuração automática); (c) escreve o PIANO a partir da transcrição do stem
#     instrumental (Basic Pitch) em todos os compassos exceto o coro c. 29–35; (d) as TROMPAS dobram a linha melódica
#     real das narrações (voz superior do teclado no áudio); (e) silêncios medidos no áudio são respeitados.
import build_score as _BS
from fractions import Fraction as _Fr
def _evpatch():
    def mk(role,bar,beat,dur,p,syl):
        from music21 import pitch as _p
        return dict(q=_Fr(_BS.Q(bar,1))+_Fr(beat)-1,dur=_Fr(dur),p=p,midi=_p.Pitch(p).midi,syl=syl,x=False,conf='alta',first=False,orig=p,bar=bar,fix5=True)
    NEW={(138,140):[(138,3,1,'G#4','al-'),(138,4,1,'A4','~'),(139,1,'3/2','B4','~'),(139,'5/2','3/2','E4','tu-'),(139,4,2,'F#4','~'),(140,2,7,'E4','ras!')],
         (143,145):[(143,3,2,'B4','Je-'),(144,1,2,'A4','sus'),(144,3,'3/2','F#4','nas-'),(144,'9/2','9/2','E4','ceu…')]}
    for role in ('S','C'):
        for (b0,b1),lst in NEW.items():
            q0=_BS.Q(b0); q1=_BS.Q(b1+1)
            if b0==143: q0=_BS.Q(143,3)
            old=[e for e in _BS.EV[role] if q0-1e-6<=e['q']<q1-1e-6 and not e['x']]
            if not old: continue
            _BS.EV[role][:]=[e for e in _BS.EV[role] if not (q0-1e-6<=e['q']<q1-1e-6 and not e['x'])]+[mk(role,*t) for t in lst]
            _BS.EV[role].sort(key=lambda e:e['q'])
    _BS.LEAD[:]=_BS.lead()
_evpatch()
from orq3 import *
import orq3
from fractions import Fraction as Fr
from music21 import pitch as _pp
from regras import cscale as RCS, chord_tones as RCT
from grid import BARS as _B
FEAT4=[]; LOG4=[]
def feat4(b0,b1,desc): FEAT4.append((b0,b1,desc))
def _sec4(q):
    b=min(int(q//4),147); return _B[b]+(_B[b+1]-_B[b])*((float(q)%4)/4)
# ---------- frases escritas à mão, com tercinas/fusas (durações em fração: 1/3, 1/6, 1/8 ...) ----------
def ph4(name,bar,beat,spec,dyn=None,txt=None,slur=False):
    q=Fr(Q(bar,beat)); first=True; evs=[]
    for tok in spec.split():
        p=tok.split(':'); d=Fr(p[1])
        if p[0]=='r': q+=d; continue
        a=ART.get(p[2]) if len(p)>2 else None
        ms=[_pp.Pitch(x).midi for x in p[0].split('+')]
        e=dict(q=q,dur=d,m=sorted(ms),art=a,pname=p[0] if '+' not in p[0] else None,hand=True)
        if first: e['dyn']=dyn; e['txt']=txt; first=False
        S(name).append(e); evs.append(e); q+=d
    if slur and len(evs)>1: evs[0]['slur_start']=True; evs[-1]['slur_end']=True
    return evs
# ---------- áudio: convenções (ataques fortes) e cortes medidos em fid4.json ----------
import json as _json
import os as _os
DATA=_os.environ.get('GLORIA_DATA',_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'data'))
FID=_json.load(open(_os.path.join(DATA,'fid4.json')))
CUTS=sorted({(x['c'],x['tempo']) for x in FID['cortes'] if x['c'] not in (9,10,148)})
ACC_SOFT=[(1,1),(5,2),(23,4),(140,4),(141,2),(141,3),(141,4),(142,1),(145,2)]
ACC_LOUD=[(35,4),(55,2),(56,2),(89,1),(102,4),(104,4),(130,1)]
# meias-medidas de cifra incerta: notas novas só nas notas comuns às leituras concorrentes do áudio
UNC={(75,0):{11,6},(77,1):{11,6},(75,1):{7,11,2},(76,0):{7,11,2},(78,0):{7,11,2},(78,1):{7,11,2},(80,1):{4,7},(82,0):{7,11,2},(82,1):{7,11}}
VOX={'Sol','Cor','Narr'}
UNP={'Guiz','Prat','Bumbo'}

# =====================================================================================
# 1) (removido no passo de fidelidade: o solo de trompa inventado dá lugar à linha real — ver seção 8)
# =====================================================================================
# 2) ENTRADA DO CORO (c. 29–35): «Nasceu! Nasceu! O Rei que veio nos salvar! Nasceu! Nasceu! Jesus veio nos amar!»
#    A solista termina «…nasceu o Salvador» no c. 29 (t. 1–3); o coro entra na anacruse do c. 29 (t. 4).
CHORO=(29,35)
clear('Fl Ob Cl Fg Hn12 Hn34 Tpt Tbn Tba Vn1 Vn2 Va Vc Cb HpR HpL PnR PnL CelR Glk Camp Guiz Timp Prat Bumbo',29,35)
# cordas
melody_div('Vn1',29,33,12,67,93,dyn='mf',txt='div. a 2 — melodia 8ª acima')
ph4('Vn1',34,1,"G5+D6:1:> B5:1/4 C6:1/4 D6:1/2 G6:1:- F#6:1/4 E6:1/4 D6:1/2 | D6:1 C6:1/4 B5:1/4 A5:1/2 B5:1/3 C6:1/3 D6:1/3 G6:1/2:^ r:1/2".replace('| ',''),dyn='ff')
ostinato('Vn2',29,29,57,74,'drive8',dyn='mf',txt='spiccato')
ostinato('Vn2',30,35,57,74,'spicc16',dyn='f',txt='spiccato (região média)')
florid('Va',29,33,55,69,dyn='mf',txt='contracanto (região média)',style='move',busy=5,seed=3)
ph4('Va',34,1,"G4:1/2 D4:1/4 G4:1/4 B4:1/2 D4:1/2 G4:1/2 D4:1/4 G4:1/4 B4:1/2 G4:1/2 D4:1/4 E4:1/4 F#4:1/4 G4:1/4 A4:1/4 B4:1/4 C5:1/4 D5:1/4 B4:1/2 C5:1/2 D5:1:^",dyn='f')
florid('Vc',29,33,48,62,dyn='mf',txt='contracanto de tenor, cantabile',style='lyric',busy=5,seed=4)
ph4('Vc',34,1,"G2:1:> D3:1/2 G3:1/2 B3:1 A3:1/2 G3:1/2 F#3:1/2 E3:1/2 D3:1/2 C3:1/2 B2:1/2 A2:1/2 G2:1:^",dyn='f')
bassline('Cb',29,33,28,43,'drive',dyn='mf')
ph4('Cb',34,1,"G1:2 G2:1 F#2:1 E2:1/2 D2:1/2 C2:1/2 B1:1/2 A1:1/2 B1:1/2 G1:1:^",dyn='f')
# madeiras
ph4('Fl',29,1,"r:3 D5:1/4 E5:1/4 F#5:1/4 A5:1/4",dyn='mf',txt='a2')
florid('Fl',30,33,79,91,dyn='f',txt='a2 — frases floreadas (respostas às crianças)',style='move',busy=4,seed=5)
ph4('Fl',34,1,"r:1 G5:1/6 A5:1/6 B5:1/6 C6:1/6 D6:1/6 E6:1/6 D6:1 B5:1/2 G5:1/2 | G5:1/4 A5:1/4 B5:1/4 C6:1/4 D6:1/4 E6:1/4 F#6:1/4 G6:1/4 G6:1 G6:1/2:^ r:1/2".replace('| ',''),dyn='ff')
role_dbl('Ob','C',29,33,0,64,84,dyn='mf',txt='com o coro (sustenta as crianças)')
ph4('Ob',34,1,"r:2 B4:1/3 C5:1/3 D5:1/3 G5:1 | F#5:1/2 E5:1/2 D5:1/2 E5:1/2 F#5:1/2 G5:1/2 G5:1/2:^ r:1/2".replace('| ',''),dyn='ff')
role_dbl('Cl','C',29,33,0,55,79,dyn='mf',txt='com o coro, uníssono (região média)')
ph4('Cl',34,1,"G4:1/2 B4:1/2 D5:1/2 B4:1/2 r:1 D4:1/3 E4:1/3 F#4:1/3 | G4:1/4 A4:1/4 B4:1/4 C5:1/4 D5:1/4 C5:1/4 B4:1/4 A4:1/4 B4:1/2 C5:1/2 D5:1/2:^ r:1/2".replace('| ',''),dyn='f')
copy_shift('Vc','Fg',29,33,-12,40,60,dyn='mf',txt='com os vc.')
ph4('Fg',34,1,"G2:1 D3:1/2 G3:1/2 B3:1 A3:1/2 G3:1/2 F#3:1/2 E3:1/2 D3:1/2 C3:1/2 B2:1/2 A2:1/2 G2:1/2:^ r:1/2",dyn='f')
# metais: contracanto das trompas na região média, intervenções rítmicas, fanfarra de resposta
counter('Hn12',30,33,57,70,dyn='f',txt='a2, contracanto marcato',art_long='marc')
ph4('Hn12',29,1,"r:2 D4:1/2:> G4:1/2 A4:1:-",dyn='mf',txt='a2')
brass_open('Hn34',29,33,47,64,2,dyn='mf',txt='vozes abertas',rh='stab')
brass_open('Tbn',29,33,40,64,3,dyn='mf',txt='vozes abertas — síncopes',rh='stab')
bassline('Tba',29,33,33,46,'half',dyn='mf')
# respostas curtas dos metais nas notas longas das crianças (c. 30, 32)
ph4('Tpt',30,3,"r:1/2 D4+F#4:1/4:> D4+F#4:1/4 r:1",dyn='f',txt='resposta')
ph4('Tpt',32,3,"r:1/2 D5:1/4:> D5:1/4 F#5:1/2 r:1/2",txt='resposta «Nas-ceu!»')
ph4('Hn34',32,3,"r:1/2 B3+F#4:1/4:> B3+F#4:1/4 D4+F#4:1/2 r:1/2")
# c. 34–35: o coro sustenta «a-mar!» por 8 tempos -> a orquestra responde e cresce até a modulação
ph4('Tpt',34,1,"r:1 D5:1/3:> D5:1/3 D5:1/3 G5:3/2:> F#5:1/4 E5:1/4",dyn='ff',txt='a2 — FANFARRA')
ph4('Tpt',35,1,"D5:1:> B4:1/2 C5:1/2 D5:1:^ G4+D5:1:^")
ph4('Hn12',34,1,"G4:1:> r:1 B3:1/3 D4:1/3 G4:1/3 B4:1:-",dyn='ff',txt='a2 — resposta')
ph4('Hn12',35,1,"A4:1/2 B4:1/2 C5:1 B4:1:^ B4+G4:1:^")
ph4('Hn34',34,1,"G3+D4:2:> G3+D4:2:- G3+D4:3:> G3+B3:1:^",dyn='f')
ph4('Tbn',34,1,"G2+D3+B3:2:> G2+D3+B3:2:- G2+D3+B3:3 G2+D3+B3:1:^",dyn='f',txt='cresc.')
ph4('Tba',34,1,"G1:2:> G1:2:- G1:3 G1:1:^",dyn='f')
hair('Hn34 Tbn Tba',34,1,35,4,'cresc')
# teclado, harpa, percussão
gliss('HpR',29,3,1,55,84,dyn='mf')
arp('HpR',30,33,55,79,pat=(0,1,2,3,2,1,2,3),sub=0.25,dyn='mf'); bassline('HpL',30,33,36,50,'half')
ph4('HpR',34,1,"G4+B4+D5+G5:1:> r:1 D5+G5+B5:1 r:1 G4+D5+G5:1 r:2 G4+B4+D5+G5:1:^",dyn='f')
rhythm_chords('PnR',29,33,60,76,3,pattern=((0,0.75),(0.75,0.75),(1.5,0.5)),dyn='mf',art='acc')
bassline('PnL',29,33,31,48,'drive',dyn='mf')
ph4('PnR',34,1,"G4+B4+D5:1:> r:1/2 G4+B4+D5:1/2 r:1 G4+B4+D5:1/2 G4+B4+D5:1/2 | G4+B4+D5:1:> r:2 G4+B4+D5+G5:1:^".replace('| ',''))
ph4('PnL',34,1,"G2+G3:2:> r:2 G2+G3:3:- G2+G3:1:^")
sparkle('CelR',30,33,72,88,every=1,dyn='mf')
for b_,p_ in ((30,'G6'),(32,'G6')):
    ph4('Glk',b_,1,f"{p_}:1/2:> D6:1/2 r:1",dyn='mf' if b_==30 else None)
ph4('Glk',34,1,"G6:1:> r:3")
for b_ in (30,32,34): ph4('Camp',b_,1,"G4:2:>",dyn='f' if b_==30 else None,txt='«Nasceu!»' if b_==30 else None)
perc('Guiz',30,35,[(0,0.5,'acc'),(0.5,0.5,None),(1,0.5,None),(1.5,0.5,None),(2,0.5,'acc'),(2.5,0.5,None),(3,0.5,None),(3.5,0.5,None)],dyn='mf')
perc('Bumbo',30,33,EPIC_BD,dyn='mf')
impact(30,'f')
impact(32,'f',tp=False); impact(34,'ff',tp=False,cym=False)
for b_ in (30,31,32,33):
    for off_,d_,a_ in ((2,0.5,'acc'),(2.5,0.25,None),(2.75,0.25,None),(3,1,'acc')):
        tp_=timp_pitch(Q(b_)+off_)
        if tp_: add('Timp',Q(b_)+off_,d_,[tp_],art=a_,**({'dyn':'mf'} if (b_==30 and off_==2) else {}))
roll(34,1,35,4,'mf',txt='rulo, cresc. molto',cym=True,cymtxt='prato susp.: ataque com baqueta dura, depois rulo')
add('Timp',Q(35,4),0.5,[timp_pitch(Q(35,4))],art='marc',dyn='ff')
hair('Vn1 Vn2 Va Vc Cb Fl Ob Cl Fg Hn12',32,1,33,5,'cresc')
for nm_ in ('Vn1','Vn2','Va','Vc','Cb','Fl','Ob','Cl','Fg','Tpt','Hn12','Hn34','Tbn','Tba','HpR','PnR','PnL','Prat','Bumbo','Timp'):
    pass
hl('Vn1 Ob Cl',29,33,'apoio às crianças (melodia 8ª acima / uníssono na região média)')
hl('Va Vc Fg',29,33,'contracantos na região média/tenor'); hl('Tpt',30,35,'respostas e FANFARRA sobre «a-mar!» (c. 34–35)')
hl('Hn12 Hn34 Tbn',29,35,'contracanto marcato, síncopes em vozes abertas, resposta à fanfarra'); hl('Fl',29,35,'frases floreadas, sextinas e escala de 16as até o Sol6')
hl('Timp Camp Glk Guiz',30,35,'células rítmicas, sinos em «Nasceu!», rulo até a convenção do c. 35 t. 4')
feat4(29,35,'Entrada do coro «Nasceu! Nasceu! O Rei que veio nos salvar!…»: tutti na região média (Cl/Ob em uníssono com as crianças, Vla./Vc./Fg. contracantos, Tpa. marcato), respostas de metais nas notas longas (c. 30 t. 3½, c. 32 t. 3½), fanfarra sobre «a-mar!» (c. 34–35) e convenção no c. 35 t. 4')

# =====================================================================================
# 3) (removido no passo de fidelidade: o interlúdio do áudio não tem melodia própria — ver seção 8)
# =====================================================================================
# 4) DIÁLOGO SOLISTA / CORAL / ORQUESTRA
def clearq(name,q0,q1):
    out=[]
    for e in S(name):
        if q0-1e-6<=e['q']<q1-1e-6: continue
        if e['q']<q0-1e-6 and e['q']+e['dur']>q0+1e-6:
            e['dur']=q0-e['q']; e.pop('tie_next',None)
        out.append(e)
    S(name)[:]=out
def lead_gaps(b0,b1,minlen=1.0,role=None):
    src=[e for e in (EV[role] if role else LEAD) if not e.get('x')] if role else [e for e in LEAD]
    src=sorted(src,key=lambda e:e['q']); q0,q1=Q(b0),Q(b1+1); out=[]
    for a,b in zip(src,src[1:]):
        end=a['q']+a['dur']; g=b['q']-end
        if a['dur']>=1.5: end=a['q']+(1 if a['dur']>=2 else Fr(1,2))   # nota longa: responde durante a sustentação
        st=Fr(round(float(end)*2),2); g=float(b['q'])-float(st)
        if g>=minlen-1e-6 and q0<=st<q1: out.append((st,min(g,3.0),a))
    return out
RH4={3:[[Fr(1,4),Fr(1,4),Fr(1,2),Fr(1,2),Fr(1,2),1],[Fr(1,3),Fr(1,3),Fr(1,3),Fr(1,2),Fr(1,2),1],[Fr(3,4),Fr(1,4),Fr(1,2),Fr(1,2),1]],
     2:[[Fr(1,4),Fr(1,4),Fr(1,2),1],[Fr(1,3),Fr(1,3),Fr(1,3),1],[Fr(1,2),Fr(1,4),Fr(1,4),1]],
     1.5:[[Fr(1,4),Fr(1,4),Fr(1,2),Fr(1,2)],[Fr(1,2),Fr(1,2),Fr(1,2)]],
     1:[[Fr(1,4),Fr(1,4),Fr(1,2)],[Fr(1,3),Fr(1,3),Fr(1,3)]]}
def _snap(m,q,lo,hi,ct=False):
    pcs=RCT(q) if ct else RCS(q)
    c=[x for x in range(max(lo,m-6),min(hi,m+6)+1) if x%12 in pcs]
    return min(c,key=lambda x:(abs(x-m),x)) if c else None
DLG=[]
def answer4(names,b0,b1,dyn=None,txt=None,minlen=1.0,style='lyric',ranges=None,role=None,seed=0,maxn=99):
    k=seed; n=0
    for st,g,prev in lead_gaps(b0,b1,minlen,role):
        if n>=maxn: break
        L=3 if g>=3 else (2 if g>=2 else (1.5 if g>=1.5 else 1))
        opts=RH4[L]
        if st%1: opts=[r for r in opts if Fr(1,3) not in r] or [[Fr(1,2)]*int(L*2)]
        rh=opts[k%len(opts)]; nm=names[k%len(names)]; k+=1
        lo,hi=(ranges or {}).get(nm, orq3.RNG.get(nm,(55,79)) if hasattr(orq3,'RNG') else (55,79))
        # contorno: inverte a direção da última frase do canto e começa em nota do acorde na região média
        lp=[e for e in LEAD if e['q']<st][-3:]
        dirn=-1 if len(lp)>=2 and lp[-1]['midi']>lp[0]['midi'] else 1
        if style=='fanfare': dirn=1
        m=_snap((lo+hi)//2 - 2*dirn,st,lo,hi,ct=True)
        if m is None: continue
        clearq(nm,st,st+sum(rh)); t=st; seq=[]
        for i,d in enumerate(rh):
            last=i==len(rh)-1
            if i>0:
                step=(2 if style=='fanfare' else 1)*dirn
                cand=m+step
                for _ in range(4):
                    if cand%12 in (RCT(t) if (style=='fanfare' or last or d>=Fr(1,2)) else RCS(t)): break
                    cand+=dirn
                if not lo<=cand<=hi: dirn=-dirn; cand=_snap(m+dirn*2,t,lo,hi,ct=True) or m
                m=cand
            a='stacc' if (style=='fanfare' and d<1 and not last) else ('acc' if i==0 else None)
            o=dict(dyn=dyn,txt=txt) if i==0 else {}
            add(nm,t,d,[m],art=a,dlg=True,**o); seq.append((t,d,m)); t+=d
        if len(seq)>1:
            S(nm)[-len(seq)]['slur_start']=True; S(nm)[-1]['slur_end']=True
        DLG.append((nm,float(st),float(sum(rh)),style)); n+=1
def echo_choir(name,b0,b1,shift=12,lo=74,hi=93,dyn=None,txt='eco do coro (diminuição)'):
    ch=sorted([e for e in EV['C'] if not e['x'] and e['syl']!='~'],key=lambda e:e['q'])
    first=True
    for st,g,prev in lead_gaps(b0,b1,1.0):
        ph=[e for e in ch if st-4<=e['q']<st]
        if len(ph)<2: continue
        if g>=2: rh=[Fr(1,2),Fr(1,2),1]
        elif g>=1.5: rh=[Fr(1,2),Fr(1,2),Fr(1,2)]
        else: rh=[Fr(1,2),Fr(1,2)]
        frag=ph[-len(rh):]; rh=rh[-len(frag):]
        pv=[x for x in S(name) if x['q']<st and x['m']]
        pv=max(pv,key=lambda x:x['q'])['m'][-1] if pv else (lo+hi)//2
        cands=[sh for sh in (0,12,24) if all(lo<=e['midi']+sh<=hi for e in frag)] or [shift]
        sh_=min(cands,key=lambda sh:abs(frag[0]['midi']+sh-pv))
        clearq(name,st,st+sum(rh)); t=st
        for i,(e,d) in enumerate(zip(frag,rh)):
            m=_snap(e['midi']+sh_,t,lo,hi,ct=(i==len(frag)-1)) or e['midi']+sh_
            o=dict(dyn=dyn,txt=txt) if first else ({'txt':'eco'} if i==0 else {})
            add(name,t,d,[m],art='ten' if i==len(frag)-1 else None,dlg=True,**o); t+=d; first=False
        DLG.append((name,float(st),float(sum(rh)),'eco'))
RNG4={'Hn12':(55,72),'Cl':(58,79),'Ob':(64,84),'Fl':(74,93),'Tpt':(62,79),'Tbn':(48,65),'Fg':(45,62),'Hn34':(48,65)}
# solista: trompas e madeiras respondem
# coral: flautas ecoam os motivos das crianças; metais intervêm entre as frases
echo_choir('Fl',93,100,dyn='mf'); echo_choir('Fl',110,125,dyn='mf')
answer4(['Tpt','Hn12','Tbn'],46,53,dyn='f',txt='intervenção (metais)',style='fanfare',ranges=RNG4,seed=5)
answer4(['Tpt','Hn12'],69,74,dyn='f',txt='intervenção (metais)',style='fanfare',ranges=RNG4,seed=6)
answer4(['Tpt','Tbn','Hn12'],101,109,dyn='f',txt='intervenção (metais)',style='fanfare',ranges=RNG4,seed=7)
answer4(['Tpt','Hn12'],126,133,dyn='ff',txt='intervenção (metais)',style='fanfare',ranges=RNG4,seed=8)
hl('Fl',93,125,'ecos dos motivos do coral infantil (refrões)')
hl('Tpt Tbn Hn12',46,133,'intervenções de metais entre as frases do coro')

# sax alto (só refrões e final): contracanto próprio em vez de notas longas
for b0,b1,dy in ((46,53,'mf'),(101,109,'mf'),(126,132,'f')):
    clear('ASx',b0,b1); florid('ASx',b0,b1,56,72,dyn=dy,txt='contracanto (sax)',style='move',busy=4,seed=b0)
hl('ASx',46,132,'contracanto próprio nos refrões e no final')
# glockenspiel dobra os ecos das flautas 8ª acima (brilho natalino em diálogo com o coro)
for nm_,st_,ln_,ty_ in list(DLG):
    if nm_=='Fl' and ty_=='eco':
        for e in [x for x in S('Fl') if st_-1e-6<=x['q']<st_+ln_-1e-6]:
            m=e['m'][0]+12
            while m>103: m-=12
            if m>=79: clearq('Glk',e['q'],e['q']+e['dur']); add('Glk',e['q'],min(e['dur'],Fr(1,2)),[m],dlg=True)
# trompetes: os golpes de 1º tempo dos refrões viram célula de fanfarra (ta–ta-ta TAA) com a voz superior subindo
NTF=0
for e in list(S('Tpt')):
    if e.get('hand') or e.get('dlg') or len(e['m'])<2 or abs(e['dur']-1)>1e-6 or (e['q']%4)!=0: continue
    q=e['q']
    if any(x is not e and q<x['q']<q+2-1e-6 for x in S('Tpt')): continue
    top=e['m'][-1]; up=_snap(top+2,q+1,60,79,ct=True) if '_snap' in dir() else None
    alt=e['m'][:-1]+[up] if up and up>top else e['m']
    S('Tpt').remove(e)
    add('Tpt',q,Fr(1,2),e['m'],art='acc',**{k:e[k] for k in ('dyn','txt') if e.get(k)})
    add('Tpt',q+Fr(1,2),Fr(1,4),e['m'],art='stacc'); add('Tpt',q+Fr(3,4),Fr(1,4),e['m'],art='stacc')
    add('Tpt',q+1,1,alt,art='marc'); NTF+=1
LOG4.append(('trompetes: golpes de 1º tempo transformados em célula de fanfarra',NTF))
# =====================================================================================
# 5) FIGURAÇÃO: nenhuma pauta apenas sustentando acordes ou repetindo notas
#    Para cada meia-medida em que a pauta só sustenta (ou repete a mesma nota/acorde), aplica uma figura idiomática
#    (bordadura em 16as, tercina de arpejo, síncope, ritmo pontuado, baixo caminhante, acorde arpejado na harpa/piano),
#    sempre com notas do acorde ou tensões diatônicas e passagens por grau (regras.py).
BRNG={'Fl':((60,96),(62,93)),'Ob':((58,91),(60,86)),'Cl':((50,89),(52,84)),'ASx':((49,80),(51,77)),'Fg':((34,75),(36,67)),
     'Hn12':((41,77),(48,74)),'Hn34':((34,72),(41,67)),'Tpt':((54,82),(57,79)),'Tbn':((40,72),(40,67)),'Tba':((28,58),(29,53)),
     'Timp':((38,55),(40,53)),'Camp':((60,77),(60,77)),'Glk':((79,108),(79,105)),'CelR':((60,108),(60,103)),'Harp':((24,103),(28,96)),'Piano':((21,108),(28,100)),
     'Sol':((55,77),(60,74)),'Cor':((55,77),(60,74)),'Vn1':((55,100),(55,93)),'Vn2':((55,100),(55,88)),'Va':((48,88),(48,81)),'Vc':((36,76),(36,69)),'Cb':((28,67),(28,55))}
SKIP_ANIM=VOX|UNP|{'Timp','Camp','Glk'}
BASSY={'Cb','Tba','PnL','HpL'}
FZ=((1,28),(36,45),(54,68),(75,92),(137,148))
PROTECT=[(n,b0,b1) for n in STAVES for (b0,b1) in FZ]+[('Hn12',36,37),('Hn34',36,37),('Tpt',36,37),('Tbn',36,37),('Tba',36,37)]+[(n,b0,b1) for n in STAVES for (b0,b1) in ((29,35),(82,82),(148,148))]
CUTQ={Q(b,t) for b,t in CUTS}
def _prot(n,q):
    b=int(q//4)+1; return any(n==x and b0<=b<=b1 for x,b0,b1 in PROTECT)
def _dyn_at(name,q):
    d='mf'
    for e in sorted(S(name),key=lambda e:e['q']):
        if e['q']>q: break
        if e.get('dyn'): d=e['dyn']
    return d
def _lead_at(q):
    return {e['midi']%12 for e in LEAD if e['q']-1e-6<=q<e['q']+e['dur']-1e-6}
def _rng(name):
    key={'HpR':'Harp','HpL':'Harp','PnR':'Piano','PnL':'Piano'}.get(name,name)
    return BRNG.get(key,((36,96),(36,96)))[1]
def _ct_next(m,q,dirn,lo,hi):
    pcs=RCT(q); x=m+dirn
    while lo<=x<=hi:
        if x%12 in pcs: return x
        x+=dirn
    return None
def _step(m,q,dirn,lo,hi):
    pcs=RCS(q); x=m+dirn
    while lo<=x<=hi and x%12 not in pcs: x+=dirn
    return x if lo<=x<=hi else None
ANIM={}
def _figure_line(name,q,n,nx,soft,k,lo,hi):
    up=_step(n,q,1,lo,hi); dn=_step(n,q,-1,lo,hi)
    c1=_ct_next(n,q,1,lo,hi) or _ct_next(n,q,-1,lo,hi)
    dirn=1 if (nx or n)>=n else -1
    pas=_step(n,q+Fr(3,2),dirn if (nx and nx!=n) else 1,lo,hi)
    if name in BASSY or (name in ('Vc','Fg') and n<52):
        o8=n+12 if n+12<=hi else (n-12 if n-12>=lo else n)
        five=_ct_next(n,q,1,lo,hi) or o8
        return [(0,Fr(3,2),n),(Fr(3,2),Fr(1,2),pas or n)] if soft else [(0,1,n),(1,Fr(1,2),five),(Fr(3,2),Fr(1,2),pas or n)]
    figs_soft=[[(0,Fr(3,2),n),(Fr(3,2),Fr(1,2),pas or up or n)],
               [(0,1,n),(1,Fr(1,3),up or n),(Fr(4,3),Fr(1,3),n),(Fr(5,3),Fr(1,3),c1 or n)],
               [(0,1,n),(1,1,c1 or n)]]
    figs_loud=[[(0,1,n),(1,Fr(1,4),up or n),(Fr(5,4),Fr(1,4),n),(Fr(3,2),Fr(1,4),dn or n),(Fr(7,4),Fr(1,4),n)],
               [(0,Fr(1,2),n),(Fr(1,2),1,c1 or n),(Fr(3,2),Fr(1,2),pas or n)],
               [(0,Fr(3,4),n),(Fr(3,4),Fr(1,4),up or n),(1,1,c1 or n)],
               [(0,1,n),(1,Fr(1,3),c1 or n),(Fr(4,3),Fr(1,3),_ct_next(c1 or n,q,1,lo,hi) or n),(Fr(5,3),Fr(1,3),c1 or n)]]
    f=(figs_soft if soft else figs_loud)
    return f[k%len(f)]
def _figure_chord(name,q,ms,soft,k,lo,hi):
    ms=sorted(ms)
    if name in ('HpR','HpL','PnR','PnL','CelR'):
        seq=ms+[ms[-1]+12] if ms[-1]+12<=hi else ms
        sub=Fr(1,2) if soft else Fr(1,4)
        out=[]; t=Fr(0); i=0; pat=list(range(len(seq)))+list(range(len(seq)-2,0,-1))
        while t<2: out.append((t,sub,[seq[pat[i%len(pat)]]])); t+=sub; i+=1
        return out
    top=ms[-1]; up=_step(top,q,1,lo,hi); c1=_ct_next(top,q,1,lo,hi)
    alt=ms[:-1]+[c1] if c1 else ms
    if soft: return [(0,Fr(3,2),ms),(Fr(3,2),Fr(1,2),alt)]   # sustenta e move só a voz superior (sem pulsar sob o rubato)
    return [(0,Fr(3,2),ms),(Fr(3,2),Fr(1,4),ms[:-1]+[up] if up else ms),(Fr(7,4),Fr(1,4),ms)] if k%2 else [(0,Fr(1,2),ms),(Fr(1,2),1,alt),(Fr(3,2),Fr(1,2),ms)]
def animate_all():
    for name in list(STAVES):
        if name in SKIP_ANIM: continue
        lo,hi=_rng(name); k=0; changed=0
        evs=sorted(S(name),key=lambda e:e['q'])
        for b in range(1,NBAR+1):
            for h in (0,2):
                q=Fr(Q(b)+h)
                if _prot(name,q) or any(Q(bb,tt) in (q,q+1) for bb,tt in CUTS if bb==b): continue
                cur=[e for e in evs if e['q']<q+2-1e-6 and e['q']+e['dur']>q+1e-6]
                if not cur: continue
                held=len(cur)==1 and cur[0]['q']<=q+1e-6 and cur[0]['q']+cur[0]['dur']>=q+2-1e-6
                ons=[e for e in cur if e['q']>=q-1e-6]
                rep=(not held) and len(ons)>=2 and len(cur)==len(ons) and all(e['m']==ons[0]['m'] for e in ons) and abs(sum(float(e['dur']) for e in ons)-2)<0.6
                if not (held or rep): continue
                e0=cur[0]
                if not e0['m'] or e0.get('ferm') or e0.get('trem') or e0.get('gl') or e0.get('hand') or e0.get('dlg'): continue
                if len(e0['m'])==1 and e0['m'][0]%12 in _lead_at(q) and name not in BASSY|{'Tpt','ASx'}: continue   # dobra da melodia: preservar (trompete/sax figuram sobre a nota longa)
                soft=_dyn_at(name,q) in ('ppp','pp','p','mp')
                nxt=[e for e in evs if e['q']>=q+2-1e-6 and e['m']]
                nx=nxt[0]['m'][-1] if nxt else None
                if len(e0['m'])==1: fig=[(t,d,[m]) for t,d,m in _figure_line(name,q,e0['m'][0],nx,soft,k+b,lo,hi)]
                else: fig=_figure_chord(name,q,e0['m'],soft,k+b,lo,hi)
                if any((not lo-2<=x<=hi+2) for _,_,ms in fig for x in ms): continue
                # substitui: corta o evento antes da meia-medida, remove o trecho e reconstrói o resto depois
                keep=dict(e0)
                for e in cur:
                    evs.remove(e)
                    if e['q']<q-1e-6:
                        a=dict(e); a['dur']=q-e['q']; a.pop('tie_next',None); a.pop('slur_end',None); evs.append(a)
                    if e['q']+e['dur']>q+2+1e-6:
                        r=dict(e); r['q']=q+2; r['dur']=e['q']+e['dur']-(q+2); r['dyn']=None; r['txt']=None; r.pop('tie_prev',None); r.pop('slur_start',None); evs.append(r)
                for i,(t,d,ms) in enumerate(fig):
                    ne=dict(q=q+t,dur=d,m=sorted(set(ms)),anim=True,art=('ten' if soft else None) if i==0 else None)
                    if i==0 and e0['q']>=q-1e-6:
                        for kk in ('dyn','txt','slur_start'): 
                            if keep.get(kk): ne[kk]=keep[kk]
                    evs.append(ne)
                evs.sort(key=lambda e:e['q']); k+=1; changed+=1
        S(name)[:]=evs; ANIM[name]=changed
animate_all()

# =====================================================================================
# 6) FIDELIDADE AO ÁUDIO: cifras incertas (notas comuns), cortes e convenções medidos no stem instrumental
ORCH=[n for n in STAVES if n not in VOX]
NUNC=0
for n in ORCH:
    if n in UNP or n=='Timp': continue
    for e in S(n):
        b=int(e['q']//4)+1; h=0 if (e['q']%4)<2 else 1
        al=UNC.get((b,h))
        if not al or e['dur']<=Fr(1,4): continue
        new=[]
        for m in e['m']:
            if m%12 not in al:
                c=[x for x in range(m-4,m+5) if x%12 in al]; m=min(c,key=lambda x:abs(x-m)); NUNC+=1
            new.append(m)
        if sorted(set(new))!=e['m']: e['m']=sorted(set(new)); e['pname']=None
LOG4.append(('cifras incertas: notas ajustadas às notas comuns das leituras concorrentes',NUNC))
NCUT=0
for b,t in CUTS:
    q0=Fr(Q(b,t)); q1=q0+1
    for n in ORCH:
        out=[]
        for e in S(n):
            if q0-1e-6<=e['q']<q1-1e-6: NCUT+=1; continue
            if e['q']<q0-1e-6 and e['q']+e['dur']>q0+1e-6:
                tail=e['q']+e['dur']-q1
                e['dur']=q0-e['q']; e.pop('tie_next',None); e.pop('ferm',None); NCUT+=1
                if tail>1e-6 and n not in UNP and not e.get('trem') and tail>=1:
                    out.append(dict(e,q=q1,dur=tail,dyn=None,txt=None,slur_start=None,tie_prev=None))
            out.append(e)
        S(n)[:]=out
LOG4.append(('cortes do áudio aplicados (eventos removidos/encurtados)',NCUT,CUTS))
def _active(n,q):
    return any(e['q']-2<=q<e['q']+e['dur']+2 for e in S(n))
NACC=0
for b,t in ACC_LOUD:
    q=Fr(Q(b,t))
    for n in ORCH:
        ons=[e for e in S(n) if abs(e['q']-q)<1e-6]
        for e in ons:
            if e.get('art') not in ('marc',): e['art']='acc'; NACC+=1
    pcs=pcs_at(q)
    for n,lo,hi,k in (('Tpt',62,77,2),('Hn34',48,65,2),('Tbn',43,62,3),('Vn2',60,76,1),('Va',53,69,1)):
        if any(abs(e['q']-q)<1e-6 for e in S(n)) or not _active(n,q): continue
        v=voicing(pcs,lo,hi,k)
        if v: clearq(n,q,q+Fr(1,2)); add(n,q,Fr(1,2),v,art='marc'); NACC+=1
    if not any(abs(e['q']-q)<1e-6 for e in S('Timp')):
        tp=timp_pitch(q)
        if tp: clearq('Timp',q,q+Fr(1,2)); add('Timp',q,Fr(1,2),[tp],art='marc'); NACC+=1
for b,t in ACC_SOFT:
    q=Fr(Q(b,t)); pcs=pcs_at(q)
    for n in ORCH:
        for e in S(n):
            if abs(e['q']-q)<1e-6 and n not in UNP and e.get('art') is None: e['art']='acc'; NACC+=1
    if not any(abs(e['q']-q)<1e-6 for e in S('HpR')):
        v=voicing(pcs,62,79,3)
        if v: clearq('HpR',q,q+Fr(1,2)); add('HpR',q,Fr(1,2),v,art='acc'); NACC+=1
LOG4.append(('convenções (ataques fortes do áudio) reforçadas',NACC,ACC_LOUD+ACC_SOFT))

# =====================================================================================
# 7) PASSES FINAIS (os mesmos da banca aprovada, refeitos sobre o material novo)
FIX4=[]
for _nm,_evs in STAVES.items():
    if _nm in VOX|UNP: continue
    for _e in _evs:
        if _e['dur']<=Fr(1,2): continue
        nm2=[]
        for _m in _e['m']:
            if _m%12 not in RCS(_e['q']) and _m%12 not in _lead_at(_e['q']):
                ct=pcs_at(_e['q']); c=[x for x in range(_m-3,_m+4) if x%12 in ct]
                n=min(c,key=lambda x:abs(x-_m)); FIX4.append((_nm,float(_e['q']),_m,n)); _m=n
            nm2.append(_m)
        if sorted(set(nm2))!=sorted(_e['m']): _e['pname']=None
        _e['m']=sorted(set(nm2))
LOG4.append(('notas longas fora da escala do acorde corrigidas',len(FIX4)))
NBR4={}
for nmx,lim in orq3.LIMB.items():
    evs=orq3._norm(S(nmx)); start=None; end=None; nb=0
    for i,e in enumerate(evs):
        if start is None or e['q']-end>=Fr(1,2)-Fr(1,1000): start=e['q']
        end=e['q']+e['dur']
        nxt=evs[i+1] if i+1<len(evs) else None
        contig=nxt is not None and nxt['q']-end<Fr(1,2)-Fr(1,1000)
        el=_sec4(end)-_sec4(start)
        if contig and el>lim:
            if e['dur']>=1:
                e['dur']-=Fr(1,2); nb+=1; start=None; end=e['q']+e['dur']; e.pop('tie_next',None)
            elif e['dur']>=Fr(1,2) and not e.get('hand'):
                e['dur']-=Fr(1,4); nb+=1; end=e['q']+e['dur']; e.pop('tie_next',None)
                if nxt['q']-end>=Fr(1,2)-Fr(1,1000): start=None
    S(nmx)[:]=evs; NBR4[nmx]=nb
LOG4.append(('respirações inseridas',NBR4))
for e in S('Tbn'):
    if len(e['m'])>1:
        lo_=e['m'][0]; up=[m+12 if m in (40,41,47) and m+12 not in e['m'] and m+12<=67 else m for m in e['m'][1:]]
        new=sorted(set([lo_]+up))
        if new!=e['m']: e['m']=new; e['pname']=None
evs=sorted(S('Tba'),key=lambda e:e['q']); out=[]
for e in evs:
    if e['dur']<=Fr(1,4)+Fr(1,1000) and out and abs(out[-1]['q']+out[-1]['dur']-e['q'])<1e-6: out[-1]['dur']+=e['dur']; continue
    out.append(e)
S('Tba')[:]=out
# ligaduras de prolongamento coerentes depois dos cortes
for n in ORCH:
    evs=sorted(S(n),key=lambda e:e['q'])
    for a,b in zip(evs,evs[1:]):
        ok=abs(a['q']+a['dur']-b['q'])<1e-6 and a['m']==b['m']
        if a.get('tie_next') and not ok: a['tie_next']=None
        if b.get('tie_prev') and not ok: b['tie_prev']=None
    if evs and evs[0].get('tie_prev'): evs[0]['tie_prev']=None
    if evs and evs[-1].get('tie_next'): evs[-1]['tie_next']=None
# deixas de letra no início das frases (grade e partes)
LYR_CUES=[]
_L=sorted([e for e in LEAD],key=lambda e:e['q'])
_txt={}
for r in ('S','C'):
    for e in EV[r]: _txt.setdefault(round(float(e['q']),3),[]).append(e)
for i,e in enumerate(_L):
    gap=e['q']-(_L[i-1]['q']+_L[i-1]['dur']) if i else 99
    if gap<1-1e-6: continue
    words=[]; j=i
    while j<len(_L) and (len(words)<5 or (words and words[-1].endswith('-'))) and len(words)<9:
        x=[y for y in _txt.get(round(float(_L[j]['q']),3),[]) if y['syl']!='~']
        if x: words.append(x[0]['syl'])
        j+=1
        if j<len(_L) and _L[j]['q']-(_L[j-1]['q']+_L[j-1]['dur'])>=1: break
    s=''
    for w in words: s+=w[:-1] if w.endswith('-') else w+' '
    LYR_CUES.append((float(e['q']),'«'+s.strip()+'…»'))

# =====================================================================================
# 8) PASSO DE FIDELIDADE AO ÁUDIO (introdução e trechos depois do coro; coro c. 29–35 intocado)
import numpy as _np, pretty_midi as _pmi, librosa as _lr
from grid import t2q as _t2q, q2t as _q2t
FEAT5=[]; LOG5=[]
def normalize(evs):
    evs=sorted(evs,key=lambda e:e['q']); out=[]
    for e in evs:
        if out and abs(out[-1]['q']-e['q'])<1e-6:
            o=out[-1]
            if abs(o['dur']-e['dur'])<1e-6 and not o.get('lyr') and not e.get('lyr'):
                o['m']=sorted(set(o['m'])|set(e['m']))
                for k,v in e.items():
                    if v and not o.get(k): o[k]=v
                continue
            if e['dur']<o['dur'] and not e.get('lyr'): continue
            out[-1]=e; continue
        if out and out[-1]['q']+out[-1]['dur']>e['q']+1e-6: out[-1]['dur']=e['q']-out[-1]['q']
        out.append(e)
    return [e for e in out if e['dur']>1e-6]
def feat5(b0,b1,desc): FEAT5.append((b0,b1,desc))
# stems do Demucs (htdemucs) do áudio original — NÃO incluídos no repositório (ver README)
STEMS=_os.environ.get('GLORIA_STEMS',_os.path.join(DATA,'stems','htdemucs','audio'))
# 8.1 energia do stem instrumental (sem vozes) por colcheia -> silêncios reais do áudio
_y,_sr=_lr.load(_os.path.join(STEMS,'no_vocals.wav'),sr=22050)
_rms=_lr.feature.rms(y=_y,hop_length=256)[0]; _rt=_lr.frames_to_time(_np.arange(len(_rms)),sr=22050,hop_length=256)
def _db(q0,q1):
    m=(_rt>=_q2t(q0))&(_rt<_q2t(q1)); return 20*_np.log10(_rms[m].mean()+1e-9) if m.any() else -99
SIL=set()
for _k in range(int(Q(149)*2)):
    if _db(_k/2,_k/2+0.5)<-46: SIL.add(_Fr(_k,2))
def _silent(q): return _Fr(int(q*2),2) in SIL
def _dynlevel(db): return 'f' if db>-21 else ('mf' if db>-26 else ('mp' if db>-32 else ('p' if db>-40 else 'pp')))
def in_fz(q):
    b=int(q//4)+1; return any(b0<=b<=b1 for b0,b1 in FZ)
NARR=((1,10),(38,42),(75,83))
def in_narr(q):
    b=int(q//4)+1; return any(b0<=b<=b1 for b0,b1 in NARR)
# 8.2 remove as camadas inventadas nas zonas de fidelidade
NREM={}
def _drop(name,pred):
    out=[];n=0
    for e in S(name):
        if pred(e): n+=1; continue
        out.append(e)
    S(name)[:]=out; NREM[name]=NREM.get(name,0)+n
for _n in list(STAVES):
    if _n in VOX: continue
    _drop(_n,lambda e:in_fz(e['q']) and (e.get('dlg') or e.get('anim')))          # respostas, ecos e figuração automática
for _n in ('CelR','Glk','HpR','HpL','ASx'):
    _drop(_n,lambda e:in_fz(e['q']))                                                # brilho/arpejos inventados
for _n in ('Fl','Ob','Cl','Fg','Hn12','Hn34','Tpt','Tbn','Tba','Timp','Camp','Guiz','Prat','Bumbo','Vn1','Cb'):
    _drop(_n,lambda e:in_narr(e['q']))                                              # narrações: só teclado, cordas suaves e a linha das trompas
_drop('Vc',lambda e:in_narr(e['q']) and int(e['q']//4)+1<=5)                      # c. 1–5: não há graves no áudio
for _n in ('Fl','Cl','Ob'):
    _drop(_n,lambda e:11<=int(e['q']//4)+1<=18 and not e.get('hand') and e['q']>=Q(11))  # coral de abertura: sem madeiras inventadas
LOG5.append(('eventos inventados removidos nas zonas de fidelidade',dict(NREM)))
# (cordas das narrações: escritas depois do piano, seção 8.3b)
# 8.3 PIANO a partir da transcrição (Basic Pitch, stem "other"), em todo o arranjo exceto o coro c. 29–35
def _bp(path,vmin):
    out=[]
    for n in _pmi.PrettyMIDI(path).instruments[0].notes:
        if n.velocity<vmin: continue
        q0=_t2q(n.start); q1=_t2q(n.end)
        if q0<0 or q0>=Q(148): continue
        out.append((q0,q1,n.pitch,n.velocity))
    return out
BPO=_bp(_os.path.join(DATA,'bp5','other.mid'),45)
PIANO_BARS=[b for b in range(1,148) if not 29<=b<=35]
clear('PnR PnL',1,28); clear('PnR PnL',36,147)
grp={}
for q0,q1,p,v in BPO:
    b=int(q0//4)+1
    if b not in PIANO_BARS: continue
    qq=_Fr(round(q0*2),2)
    if qq>=Q(148) or (29<=int(qq//4)+1<=35): continue
    if p>89 or p<36: continue
    if p%12 not in RCS(qq): continue
    hand='PnR' if p>=60 else 'PnL'
    d=max(_Fr(1,2),_Fr(round(q1*2),2)-qq); d=min(d,_Fr(2))
    grp.setdefault((hand,qq),[]).append((p,v,d))
NPN=0; lastdyn={}
for (hand,qq),lst in sorted(grp.items(),key=lambda x:x[0][1]):
    ps=sorted({p for p,_,_ in lst})
    if hand=='PnR':
        top=ps[-1]; ps=[p for p in ps if p>=top-12][-3:]
    else:
        lo=ps[0]; ps=[p for p in ps if p<=lo+12][:2]
    d=max(dd for _,_,dd in lst)
    if int((qq+d-_Fr(1,1000))//4)+1 in range(29,36): d=Q(29)-qq
    if d<=0: continue
    lvl=_dynlevel(_db(Q(int(qq//4)+1),Q(int(qq//4)+2)))
    o={}
    if lastdyn.get(hand)!=lvl: o['dyn']=lvl; lastdyn[hand]=lvl
    add(hand,qq,d,ps,bp5=True,**o); NPN+=1
S('PnR')[:]=normalize(S('PnR')); S('PnL')[:]=normalize(S('PnL'))
for e in S('PnR'):
    if abs(e['q'])<1e-6: e['txt']='Piano — figuras do áudio (transcrição)'; break
LOG5.append(('acordes/notas de piano escritos a partir da transcrição do áudio',NPN))
# 8.3b cordas nas narrações: sustentam SÓ as classes de altura que o piano transcrito faz soar em cada meia-medida
def _pcs_piano(q0,q1):
    w={}
    for nm_ in ('PnR','PnL'):
        for e in S(nm_):
            ov=min(q1,e['q']+e['dur'])-max(q0,e['q'])
            if ov>0:
                for m in e['m']: w[m%12]=w.get(m%12,0)+float(ov)
    return [p for p,_ in sorted(w.items(),key=lambda x:-x[1])]
for b0,b1 in NARR:
    clear('Vn2 Va Vc',b0,b1)
    for _n,lo,hi,k in (('Vn2',60,74,2),('Va',53,67,1),('Vc',43,55,1)):
        first=True; prev=None
        for b in range(b0,b1+1):
            if _n=='Vc' and b<=5: continue
            for h in (0,2):
                q=_Fr(Q(b)+h)
                if _db(q,q+2)<-40: prev=None; continue
                pcs=_pcs_piano(q,q+2)[:3]
                if len(pcs)<2: prev=None; continue
                v=voicing(pcs,lo,hi,k,prev) if _n!='Vc' else [min([m for m in range(lo,hi+1) if m%12==pcs[0]] or [None])]
                if not v or v[0] is None: continue
                evs=S(_n)
                if prev==v and evs and abs(evs[-1]['q']+evs[-1]['dur']-q)<1e-6: evs[-1]['dur']+=2; continue
                o=dict(dyn='pp',txt='con sord., sustenido' if _n!='Vc' else 'sustenido, sem vibrato') if first else {}
                add(_n,q,2,v,**o); first=False; prev=v

feat5(1,28,'Piano presente desde o c. 1 com as figuras do áudio (colcheias em acorde G–Am/G, sustentações nas falas)')
feat5(36,147,'Piano transcrito do áudio em todo o trecho após o coro (substitui os padrões genéricos de arpejo/acorde)')
# 8.4 TROMPAS: linha melódica real das narrações = voz superior do teclado no áudio
MEL=[]
for b0,b1 in NARR:
    # voz superior SOANDO (não só ataques) por colcheia, a partir das notas transcritas (Mi4 para cima)
    tops=[]
    for k in range(int(Q(b0)*2),int(Q(b1+1)*2)):
        t=_Fr(k,2); snd=[(p,v) for q0,q1,p,v in BPO if q0<=t+_Fr(1,4)<q1 and 64<=p<=90 and v>=50 and p%12 in RCS(t)]
        tops.append((t,max(snd)[0] if snd else None))
    # novas notas só quando a voz superior muda; repetições viram notas longas (legato)
    cur=None
    for t,p in tops:
        if p is None:
            if cur: MEL.append(cur); cur=None
            continue
        if cur and cur[2]==p and cur[1]<3: cur[1]+=_Fr(1,2); continue
        if cur: MEL.append(cur)
        cur=[t,_Fr(1,2),p,b0]
    if cur: MEL.append(cur)
clear('Hn12',1,10); clear('Hn12',38,42); clear('Hn12',75,83)
NHN=0; firstb=set(); prev=None; lastend=None
for qq,d,p,b0 in MEL:
    if d<_Fr(1,2): continue
    cands=[p+12*k for k in range(-4,3) if 53<=p+12*k<=72]
    if not cands: continue
    if prev is None or (lastend is not None and qq-lastend>=2): m=min(cands,key=lambda x:abs(x-64))
    else: m=min(cands,key=lambda x:abs(x-prev))
    o={}
    if b0 not in firstb:
        o=dict(dyn='p',txt='1. — melodia da narração (linha superior do teclado no áudio)'); firstb.add(b0)
    add('Hn12',qq,d,[m],hand=True,**o); NHN+=1; prev=m; lastend=qq+d
# ligaduras de expressão por frase (pausas >= 1 tempo separam frases)
_h=sorted([e for e in S('Hn12') if e.get('hand') and in_narr(e['q'])],key=lambda e:e['q']); _ph=[]
for e in _h:
    if _ph and e['q']-(_ph[-1][-1]['q']+_ph[-1][-1]['dur'])<1: _ph[-1].append(e)
    else: _ph.append([e])
for ph in _ph:
    if len(ph)>1: ph[0]['slur_start']=True; ph[-1]['slur_end']=True
S('Hn12')[:]=normalize(S('Hn12'))
LOG5.append(('notas da linha melódica das narrações nas trompas',NHN))
feat5(1,10,'Trompa 1 toca a linha melódica real da narração (voz superior do teclado no áudio), sem notas inventadas')
feat5(38,42,'Trompa 1: linha melódica real da 2ª narração')
feat5(75,83,'Interlúdio: sem solo de flauta (o áudio não tem melodia própria); trompa 1 dobra a linha superior do teclado; cordas pp')
# 8.4b compassos em que o áudio só sustenta (≤ 7 ataques transcritos): sem ostinatos/percussão inventados
_ons=_np.array([q0 for q0,q1,p,v in BPO if v>=50])
SPARSE=[b for b in range(1,148) if in_fz(Q(b)) and not in_narr(Q(b)) and ((_ons>=Q(b))&(_ons<Q(b+1))).sum()<=7]
NSUS=0
for b in SPARSE:
    for _n in list(STAVES):
        if _n in VOX or _n in ('PnR','PnL'): continue
        evs=[e for e in S(_n) if Q(b)-1e-6<=e['q']<Q(b+1)-1e-6 and e['m']]
        if _n in UNP:
            if evs: clear(_n,b,b); NSUS+=len(evs)
            continue
        if len(evs)<4: continue
        halves_=[]
        for h in (0,2):
            he=[e for e in evs if Q(b)+h-1e-6<=e['q']<Q(b)+h+2-1e-6]
            halves_.append(he[0] if he else None)
        d0=next((e.get('dyn') for e in evs if e.get('dyn')),None); t0=next((e.get('txt') for e in evs if e.get('txt')),None)
        clear(_n,b,b)
        for i,(h,e) in enumerate(zip((0,2),halves_)):
            if e is None: continue
            o={}
            if i==0 and d0: o['dyn']=d0
            if i==0 and t0: o['txt']=t0
            add(_n,_Fr(Q(b)+h),2,e['m'],**o)
        NSUS+=1
LOG5.append(('compassos sustentados no áudio: figuração/percussão inventada trocada por notas longas',NSUS,SPARSE))
# 8.5 silêncios do áudio (≥ 1 tempo) nas zonas de fidelidade: ninguém toca
NSIL=0
def _sil_run(q):
    return all(_silent(q+_Fr(k,2)) for k in range(2))
for _n in list(STAVES):
    if _n in VOX: continue
    out=[]
    for e in sorted(S(_n),key=lambda e:e['q']):
        b=int(e['q']//4)+1
        if not in_fz(e['q']) or b>=148 or e.get('bp5'):
            out.append(e); continue
        if _sil_run(_Fr(int(e['q']*2),2)): NSIL+=1; continue
        t=_Fr(int(e['q']*2),2)+_Fr(1,2)
        while t<e['q']+e['dur']-1e-6:
            if _sil_run(t):
                e['dur']=t-e['q']; e.pop('tie_next',None); e.pop('ferm',None); NSIL+=1; break
            t+=_Fr(1,2)
        if e['dur']>1e-6: out.append(e)
    S(_n)[:]=out
LOG5.append(('notas removidas/encurtadas nos silêncios medidos no áudio',NSIL))
# 8.5b cortes do áudio (mesma lista medida da entrega anterior) valem também para o piano e para as notas longas novas
NCUT5=0
for b,t in CUTS:
    q0=_Fr(Q(b,t)); q1=q0+1
    for n in ORCH:
        out=[]
        for e in S(n):
            if q0-1e-6<=e['q']<q1-1e-6: NCUT5+=1; continue
            if e['q']<q0-1e-6 and e['q']+e['dur']>q0+1e-6:
                e['dur']=q0-e['q']; e.pop('tie_next',None); e.pop('ferm',None); NCUT5+=1
            out.append(e)
        S(n)[:]=out
LOG5.append(('cortes do áudio reaplicados (piano e notas novas)',NCUT5))
# respiração da trompa 1 antes de cada narração (colcheia de pausa)
for b0,b1 in NARR:
    q=_Fr(Q(b0))
    for e in S('Hn12'):
        if e['q']<q-1e-6 and e['q']+e['dur']>q-_Fr(1,2)+1e-6:
            e['dur']=max(_Fr(1,4),q-_Fr(1,2)-e['q']); e.pop('tie_next',None)
# respiração dentro da linha da trompa nas narrações: pausa ≥ colcheia a cada 2 compassos no máximo
for b0,b1 in NARR:
    evs=sorted([e for e in S('Hn12') if Q(b0)-1e-6<=e['q']<Q(b1+1)-1e-6],key=lambda e:e['q'])
    start=None; prev_end=None; drop=[]
    for e in evs:
        if prev_end is None or e['q']-prev_end>=_Fr(1,2)-1e-6: start=e['q']
        if e['q']+e['dur']-start>8:
            if e['dur']>=1: e['dur']-=_Fr(1,2); e.pop('tie_next',None); e['slur_end']=True
            else: drop.append(e)
            start=None; prev_end=e['q']+(e['dur'] if e not in drop else 0); continue
        prev_end=e['q']+e['dur']
    S('Hn12')[:]=[e for e in S('Hn12') if all(e is not d for d in drop)]
# 8.6 notas longas fora da escala do acorde (mesma regra dos passes finais) e ligaduras coerentes
for _nm,_evs in STAVES.items():
    if _nm in VOX|UNP: continue
    for _e in _evs:
        if _e['dur']<=_Fr(1,2) or not _e['m']: continue
        nm2=[]
        for _m in _e['m']:
            if _m%12 not in RCS(_e['q']) and _m%12 not in _lead_at(_e['q']):
                ct=pcs_at(_e['q']); c=[x for x in range(_m-3,_m+4) if x%12 in ct]; _m=min(c,key=lambda x:abs(x-_m))
            nm2.append(_m)
        if sorted(set(nm2))!=sorted(_e['m']): _e['pname']=None
        _e['m']=sorted(set(nm2))
for n in ORCH:
    evs=sorted(S(n),key=lambda e:e['q'])
    for a,b in zip(evs,evs[1:]):
        ok=abs(a['q']+a['dur']-b['q'])<1e-6 and a['m']==b['m']
        if a.get('tie_next') and not ok: a['tie_next']=None
        if b.get('tie_prev') and not ok: b['tie_prev']=None
    if evs and evs[0].get('tie_prev'): evs[0]['tie_prev']=None
    if evs and evs[-1].get('tie_next'): evs[-1]['tie_next']=None
    S(n)[:]=evs
# hairpins que ficaram sem notas
HAIR[:]=[h for h in HAIR if any(h[1]-1e-6<=e['q']<h[2] for e in S(h[0]))]
feat5(138,145,'Melodia: ritmo corrigido conforme o áudio em c. 138–141 («al-tu-ras!») e 143–145 («Je-sus nas-ceu…»); alturas inalteradas')
