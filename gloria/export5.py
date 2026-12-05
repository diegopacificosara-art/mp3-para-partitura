import sys, json
from orq5 import *
from music21 import harmony as h21
from music21 import bar as m21bar
from lyrics import L
from grid import t2q
SH=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']
def figure_at(bar_,half):
    import re as _re
    s=tsym(CH[bar_][half],semi(bar_)); s=_re.sub(r'([A-G])b',r'\1-',s); return s.replace('dim','dim7')
_sp={}
def spell(m,q):
    b=int(q//4)+1; half=int((q%4)//2); f=figure_at(b,half)
    if f not in _sp:
        cs=h21.ChordSymbol(f); _sp[f]={p.pitchClass:p.name for p in cs.pitches}
    FLN=['C','D-','D','E-','E','F','G-','G','A-','A','B-','B']
    nm=_sp[f].get(m%12,(FLN if b in (36,37) else SH)[m%12])
    p=pitch.Pitch(nm); p.octave=4
    while p.midi<m: p.octave+=1
    while p.midi>m: p.octave-=1
    return p.nameWithOctave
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
ALLOWED=[4,3,2,1.5,1,0.75,0.5,0.25,0.125]
def chunks(off,dur):
    res=[]
    if abs((off*8)%1)>1e-6 or abs((dur*8)%1)>1e-6: return [(off,dur)]   # tercinas/sextinas: valor único
    while dur>1e-6:
        for c in ALLOWED:
            if c>dur+1e-6: continue
            end=off+c
            if off%1>1e-6:
                nb=(off//1)+1
                if c in (1,1.5) and abs(off%0.5)<1e-6 and not (off<2<end-1e-6): pass
                elif end>nb+1e-6: continue
            if c>=3 and off>1e-6: continue
            if off<2-1e-6 and end>2+1e-6 and off>1e-6: continue
            if abs((off*8)%1)>1e-6: continue
            res.append((off,c)); off+=c; dur-=c; break
        else:
            res.append((off,dur)); break
    return res
PERC={'Guiz','Prat','Bumbo'}
def build_part(name,evs):
    evs=normalize(evs); by_bar={b:[] for b in range(1,NBAR+1)}
    for e in evs:
        q=e['q']; d=e['dur']; part_i=0
        while d>1e-6:
            b=int(q//4)+1
            if b>NBAR: break
            off=q-(b-1)*4; c=min(d,4-off)
            by_bar[b].append(dict(e,off=off,d=c,cont=part_i>0,more=d-c>1e-6)); q+=c; d-=c; part_i+=1
    return by_bar
def mk_note(name,ev,piece_i,npieces,q_abs):
    m=ev['m']
    if name in PERC:
        n=note.Unpitched(); n.displayStep='C'; n.displayOctave=5
    elif len(m)==1:
        n=note.Note(ev.get('pname') or spell(m[0],q_abs))
    else:
        n=chord.Chord([spell(x,q_abs) for x in m])
    if ev.get('x'): n.notehead='x'
    tied_prev = ev['cont'] or piece_i>0 or bool(ev.get('tie_prev'))
    tied_next = ev['more'] or piece_i<npieces-1 or bool(ev.get('tie_next'))
    if (name not in PERC or ev.get('tie_prev') or ev.get('tie_next')) and (tied_prev or tied_next):
        n.tie=tie.Tie('continue' if tied_prev and tied_next else ('start' if tied_next else 'stop'))
    return n
def fill_measure(meas,items,name):
    items=sorted(items,key=lambda x:x['off']); t=0.0; seq=[]
    for it in items:
        if it['off']>t+1e-6: seq.append(('r',t,it['off']-t,None))
        seq.append(('n',it['off'],it['d'],it)); t=it['off']+it['d']
    if t<4-1e-6: seq.append(('r',t,4-t,None))
    if not items:
        r=note.Rest(); r.duration=duration.Duration(4); r.fullMeasure=True; meas.insert(0,r); return []
    made=[]
    for kind,off,d,it in seq:
        pcs=chunks(off,d)
        for i,(o,c) in enumerate(pcs):
            el=note.Rest() if kind=='r' else mk_note(name,it,i,len(pcs),(meas.number-1)*4+o)
            el.duration=duration.Duration(c)
            meas.insert(o,el)
            if kind=='n': made.append((el,it,i,len(pcs)))
    return made
def decorate(meas,made,name,state):
    for el,it,i,npc in made:
        if not isinstance(el,note.Rest): state['els'].append(((meas.number-1)*4+el.offset,el))
        if it.get('gl')=='start' and i==0: state['gl']=el
        if it.get('gl')=='end' and i==0 and state.get('gl') is not None:
            g=spanner.Glissando([state['gl'],el]); g.lineType='wavy'; state['spanners'].append(g); state['gl']=None
        if i==0 and not it['cont']:
            if it.get('dyn'): meas.insert(el.offset,dynamics.Dynamic(it['dyn']))
            if it.get('txt'):
                te=expressions.TextExpression(it['txt']); te.style.fontStyle='italic'; meas.insert(el.offset,te)
            if it.get('art')=='stacc': el.articulations.append(articulations.Staccato())
            if it.get('art')=='acc': el.articulations.append(articulations.Accent())
            if it.get('art')=='ten': el.articulations.append(articulations.Tenuto())
            if it.get('art')=='marc': el.articulations.append(articulations.StrongAccent())
            if it.get('lyr'):
                l=it['lyr']; el.lyrics.append(note.Lyric(text=l['text'],syllabic=l['syllabic']))
            if it.get('conftxt'):
                te=expressions.TextExpression(it['conftxt']); te.style.fontSize=7; meas.insert(el.offset,te)
        if it.get('trem') and not isinstance(el,note.Rest):
            el.expressions.append(expressions.Tremolo(numberOfMarks=it['trem']))
        if it.get('ferm') and i==npc-1 and not it['more']:
            el.expressions.append(expressions.Fermata())
        if it.get('slur_start') and i==0 and not it['cont']: state['slur']=[el]
        elif state.get('slur') is not None and not isinstance(el,note.Rest):
            if el not in state['slur']: state['slur'].append(el)
        if it.get('slur_end') and i==npc-1 and not it['more'] and state.get('slur'):
            if len(state['slur'])>1: state['spanners'].append(spanner.Slur(state['slur']))
            state['slur']=None
def vocal_events(role):
    out=[]; evs=EV[role]; cont=False
    for idx,e in enumerate(evs):
        syl=e['syl']; d=dict(q=e['q'],dur=e['dur'],m=[e['midi']],pname=e['p'],x=e['x'])
        nxt=evs[idx+1] if idx+1<len(evs) else None
        nxt_mel = nxt and nxt['syl']=='~' and abs(nxt['q']-(e['q']+e['dur']))<1e-6
        if syl!='~':
            hy=syl.endswith('-'); t=syl.rstrip('-')
            sy=('middle' if hy else 'end') if cont else ('begin' if hy else 'single')
            cont=hy; d['lyr']=dict(text=t,syllabic=sy)
            if nxt_mel: d['slur_start']=True
        else:
            if not nxt_mel: d['slur_end']=True
        if e['first'] and e['conf']=='baixa': d['conftxt']='(conf. baixa)'
        if e['first'] and e['x']: d['txt']='falado / sussurrado'
        out.append(d)
    return out
S('Sol').extend(vocal_events('S')); S('Cor').extend(vocal_events('C'))
VDYN={11:'p',21:'mp',29:'f',43:'p',44:'mf',46:'f',53:'mp',59:'mp',69:'f',84:'mf',88:'mf',93:'mf',101:'mf',105:'f',110:'f',114:'f',126:'ff',134:'ff',139:'p',142:'p',143:'mp',145:'f'}
for nm in ('Sol','Cor'):
    for b,dy in VDYN.items():
        c=[e for e in S(nm) if Q(b)<=e['q']<Q(b+3)]
        if c: c[0]['dyn']=dy
for nm,evs in STAVES.items():
    for e in evs:
        if e['q']<Q(142)-1e-6 and e['q']+e['dur']>=Q(142)-1e-6 and e['q']>=Q(136): e['ferm']=True
import collections
# ===== BANCA r1: ajustes de escrita (sem mexer em melodia/harmonia) =====
BANCA_EXP=[]
# (a) piano e harpa: acordes com abertura > 9ª maior (piano) / > 10ª (harpa) numa mão -> fecha a posição
for _st,_lim in (('PnR',14),('PnL',14),('HpR',15),('HpL',15)):
    for e in S(_st):
        while len(e['m'])>1 and e['m'][-1]-e['m'][0]>_lim:
            lo_=e['m'][0]; rest_=e['m'][1:]
            up=lo_+12
            e['pname']=None
            if up<=e['m'][-1] and up not in rest_ and (max(rest_+[up])-min(rest_+[up]))<=_lim: e['m']=sorted(rest_+[up])
            else: e['m']=rest_
            BANCA_EXP.append((_st,int(e['q']//4)+1,'posição fechada'))
# (b) harpa: um pedal por letra -> elimina, em cada compasso, a nota cuja letra conflita com outra alteração
def _letter(m,q): 
    n=spell(m,q); return n[0], n[1:-1]
for _b in range(1,NBAR+1):
    evs=[(st,e) for st in ('HpR','HpL') for e in S(st) if Q(_b)<=e['q']<Q(_b+1)]
    seen={}
    for st,e in sorted(evs,key=lambda x:x[1]['q']):
        for m in e['m']: seen.setdefault(_letter(m,e['q'])[0],collections.Counter())[_letter(m,e['q'])[1]]+=1
    for L_,c in seen.items():
        if len(c)>1:
            minority=min(c,key=lambda k:c[k])
            for st,e in evs:
                nm2=[]
                for m in e['m']:
                    if _letter(m,e['q'])==(L_,minority):
                        pcs=[p for p in pcs_at(e['q']) if not (spell(p+60,e['q'])[0]==L_)]
                        cand=[x for x in range(m-4,m+5) if x%12 in pcs]
                        if cand: nm2.append(min(cand,key=lambda x:abs(x-m)))
                    else: nm2.append(m)
                if sorted(set(nm2))!=e['m']: e['pname']=None
                e['m']=sorted(set(nm2))
            BANCA_EXP.append(('Harp',_b,f'conflito de pedal {L_}{"/".join(c)} resolvido'))
    for st in ('HpR','HpL'): S(st)[:]=[e for e in S(st) if e['m']]
# (c) harpa: indicações de pedal (diagrama no c.1, 36, 38 e cada troca)
ACC={'':'♮','#':'♯','-':'♭'}
PED_TXT={}
_state={'D':'','C':'','B':'','E':'','F':'#','G':'','A':''}
_keys={1:{'D':'','C':'','B':'','E':'','F':'#','G':'','A':''},36:{'D':'','C':'','B':'-','E':'-','F':'','G':'','A':'-'},38:{'D':'#','C':'#','B':'','E':'','F':'#','G':'#','A':''}}
for _b in range(1,NBAR+1):
    used={}
    for st in ('HpR','HpL'):
        for e in S(st):
            if Q(_b)<=e['q']<Q(_b+1):
                for m in e['m']:
                    L_,a_=_letter(m,e['q']); used.setdefault(L_,a_)
    if _b in _keys:
        new=dict(_keys[_b]); new.update(used); _state=new
        PED_TXT[_b]='Pedais: '+' '.join(L_+ACC[_state[L_]] for L_ in 'DCB')+' | '+' '.join(L_+ACC[_state[L_]] for L_ in 'EFGA')
    else:
        ch=[L_ for L_,a_ in used.items() if _state.get(L_)!=a_]
        if ch:
            for L_ in ch: _state[L_]=used[L_]
            PED_TXT[_b]='ped. '+' '.join(L_+ACC[_state[L_]] for L_ in ch)
# (d) cordas: “div.” ao entrar em acordes e “unis.” ao voltar a uma nota
for _st in ('Vn1','Vn2','Va','Vc','Cb'):
    evs=normalize(list(S(_st))); S(_st)[:]=evs; multi=False; _end=-99
    for e in evs:
        if e.get('x'): continue
        if e['q']-_end>=4-1e-6: multi=False
        _end=e['q']+e['dur']
        if len(e['m'])>1 and not multi:
            multi=True
            if not (e.get('txt') and 'div' in e['txt']): e['txt']=((e.get('txt')+' — ') if e.get('txt') else '')+'div.'
        elif len(e['m'])==1 and multi:
            # só marca “unis.” se o trecho em uma nota durar >= 1 compasso (notas curtas dentro do divisi ficam a 2 em uníssono)
            nxt_ch=[x for x in evs if x['q']>e['q'] and len(x['m'])>1]
            if nxt_ch and nxt_ch[0]['q']-e['q']<4-1e-6: continue
            multi=False; e['txt']=((e.get('txt')+' — ') if e.get('txt') else '')+'unis.'
import collections
for _st in ('Fl','Ob','Cl','ASx','Fg','Hn12','Hn34','Tpt','Tbn','Tba','Vn1','Vn2','Va','Vc','Cb'):
    evs=normalize(list(S(_st))); S(_st)[:]=evs
    for a_,b_ in zip(evs,evs[1:]):
        if abs(b_['q']-(a_['q']+a_['dur']))<0.5-1e-6 and abs(max(b_['m'])-max(a_['m']))>12 and a_['dur']>=1:
            a_['dur']=b_['q']-a_['q']-Fr(1,2); BANCA_EXP.append((_st,int(a_['q']//4)+1,'respiro/troca de posição antes de salto > 8ª'))
ORDER=[('Fl','Flautas 1–2','Fl.',instrument.Flute,'treble'),('Ob','Oboés 1–2','Ob.',instrument.Oboe,'treble'),
 ('Cl','Clarinetes em Si♭','Cl.',instrument.Clarinet,'treble'),('ASx','Sax alto em Mi♭','Sax. a.',instrument.AltoSaxophone,'treble'),
 ('Fg','Fagotes 1–2','Fg.',instrument.Bassoon,'bass'),
 ('Hn12','Trompas 1–2 em Fá','Tpa. 1–2',instrument.Horn,'treble'),('Hn34','Trompas 3–4 em Fá','Tpa. 3–4',instrument.Horn,'treble'),
 ('Tpt','Trompetes em Si♭','Tpt.',instrument.Trumpet,'treble'),('Tbn','Trombones 1–3','Tbn.',instrument.Trombone,'bass'),('Tba','Tuba','Tba.',instrument.Tuba,'bass'),
 ('Timp','Tímpanos','Timp.',instrument.Timpani,'bass'),('Camp','Sinos tubulares','Camp.',instrument.TubularBells,'treble'),
 ('Glk','Glockenspiel','Glock.',instrument.Glockenspiel,'treble'),('Guiz','Sleigh bells','Guiz.',instrument.Percussion,'perc'),
 ('Prat','Pratos','Prat.',instrument.Cymbals,'perc'),('Bumbo','Bumbo','Bb.',instrument.BassDrum,'perc'),
 ('Harp','Harpa','Hp.',instrument.Harp,'grand'),('CelR','Celesta','Cel.',instrument.Celesta,'treble'),('Piano','Piano','Pno.',instrument.Piano,'grand'),
 ('Narr','Narração','Narr.',instrument.Vocalist,'narr'),('Sol','Solista (criança)','Sol.',instrument.Vocalist,'treble'),('Cor','Coral infantil','Coro',instrument.Vocalist,'treble'),
 ('Vn1','Violinos I','Vl. I',instrument.Violin,'treble'),('Vn2','Violinos II','Vl. II',instrument.Violin,'treble'),('Va','Violas','Vla.',instrument.Viola,'alto'),
 ('Vc','Violoncelos','Vc.',instrument.Violoncello,'bass'),('Cb','Contrabaixos','Cb.',instrument.Contrabass,'bass')]
TEMPI={1:('Rubato, com narração',100),11:('Dolce',110),21:('Allegro moderato',125),139:('Poco meno mosso',112),145:('Lento',95)}
REH={11:'A',21:'B',29:'C',36:'D',46:'E',54:'F',59:'G',69:'H',75:'I',84:'J',93:'K',101:'L',110:'M',126:'N',134:'O',142:'P'}
SYS_TXT={138:'rit.',144:'rit.'}
SECT={1:'INTRODUÇÃO (narração)\npiano e trompa — melodia da narração',11:'INTRODUÇÃO CORAL\n«Uma luz vai brilhar…»',19:'PONTE instrumental\n(soli de trompas)',21:'ESTROFE 1 (solista)\n«Numa pequena cidade…»',
29:'ENTRADA DO CORO (anacruse no 4º tempo)\n«Nasceu! Nasceu! O Rei que veio nos salvar!»',36:'PONTE\nmodulação Mi♭ → Mi',38:'INTERLÚDIO (narração)\n«E naquela mesma noite…»',43:'PRÉ-REFRÃO\n«Glória a Deus nas alturas!»',
46:'REFRÃO 1\n«Glória! Glória! Jesus nasceu!»',54:'PERGUNTA E RESPOSTA\n«Quem nasceu? Jesus!»',59:'ESTROFE 2 (solista)\n«Uma estrela lá no céu…»',
69:'CORO\n«O Rei nasceu!»',75:'INTERLÚDIO (piano, cordas, trompa — narração)\n«Talvez você esteja pensando…»',84:'PONTE (solista e coro)\n«Se existe medo…»',
93:'PRÉ-REFRÃO\n«Ele é a luz!»',101:'REFRÃO FINAL\n«Glória! Glória! Jesus nasceu!»',110:'CORO\n«Jesus nasceu!»',114:'CORO E SOLISTA\n«Ele nasceu! Para nos dar…»',
126:'FINAL\n«Jesus nasceu! O Rei dos reis»',134:'FINAL\n«Glória a Deus nas alturas!»',142:'CODA\n«Feliz Natal… Jesus nasceu…»'}
def wrap(t,n=30):
    w=t.split(); lines=['']
    for x in w:
        if len(lines[-1])+len(x)+1>n: lines.append(x)
        else: lines[-1]=(lines[-1]+' '+x).strip()
    return '\n'.join(lines)
NARR=[]
for r,a,b_,t in L:
    if r=='N':
        q=t2q(a); nb=int(q//4)+1; beat=int((q-(nb-1)*4))
        NARR.append((nb,beat,t))
def make_staff(name,evs,clefname,inst,partname,abbr,top=False,chords=False,kind=None,only_parts=None):
    P=stream.PartStaff() if kind in ('R','L') else stream.Part()
    if kind!='L':
        io=inst(); io.partName=partname; io.partAbbreviation=abbr; io.instrumentName=partname; io.instrumentAbbreviation=abbr
        if name=='CelR': io.transposition=interval.Interval('P8')
        if name=='Glk': io.transposition=interval.Interval('P15')
        P.insert(0,io)
    P.partName=partname; P.partAbbreviation=abbr
    by=build_part(name,evs); state={'spanners':[],'els':[]}
    for b in range(1,NBAR+1):
        M=stream.Measure(number=b)
        if b==1:
            M.insert(0,{'treble':clef.TrebleClef,'bass':clef.BassClef,'alto':clef.AltoClef,'perc':clef.PercussionClef}[clefname]())
            M.insert(0,key.KeySignature(0 if clefname=='perc' or name=='Timp' else 1))
            M.insert(0,meter.TimeSignature('4/4'))
            if clefname=='perc' or name=='Narr': M.insert(0,layout.StaffLayout(staffLines=1))
        if b==38 and clefname!='perc' and name!='Timp': M.insert(0,key.KeySignature(4))
        if top:
            if b in TEMPI:
                txt,bpm=TEMPI[b]; M.insert(0,tempo.MetronomeMark(text=txt,number=bpm,referent=note.Note(type='quarter')))
            if b in REH: M.insert(0,expressions.RehearsalMark(REH[b]))
            if b in SYS_TXT: M.insert(0,expressions.TextExpression(SYS_TXT[b]))
            if b in SECT:
                te=expressions.TextExpression('§'+SECT[b]); te.style.fontWeight='bold'; te.placement='above'; M.insert(0,te)
            if b in (75,79,84,139) or (b in SECT and b>1): M.insert(0,layout.SystemLayout(isNew=True))
            if b not in SECT:
                for cq,ct in LYR_CUES:
                    if int(cq//4)+1==b:
                        te=expressions.TextExpression('§'+ct.replace('……','…').replace('‿',' ')); te.style.fontStyle='italic'; te.placement='above'; M.insert(Fr(cq)-(b-1)*4,te)
        if chords:
            for hf in (0,1):
                f=figure_at(b,hf)
                prevf=figure_at(b,0) if hf==1 else (figure_at(b-1,1) if b>1 else None)
                if f!=prevf: M.insert(hf*2,h21.ChordSymbol(f))
        if name=='HpR' and b in PED_TXT:
            te=expressions.TextExpression(PED_TXT[b]); te.style.fontSize=7; te.placement='below'; M.insert(0,te)
        if name=='Tbn' and b==1: M.insert(0,expressions.TextExpression('Tbn. 3 = trombone baixo (rotores Fá/Sol♭)'))
        if name=='Timp' and b==1: M.insert(0,expressions.TextExpression('Afinação: Mi2, Lá2, Si2, Ré3 (Si♭2 nos cc. 36–37)'))
        if name=='Cor' and b==11: M.insert(0,expressions.TextExpression('uníssono'))
        if name=='Narr':
            if b==1: M.insert(0,expressions.TextExpression('fala livre, ad lib., sobre a música'))
            for nb,beat,t in NARR:
                if nb==b:
                    te=expressions.TextExpression(wrap('«'+t+'»')); te.style.fontStyle='italic'; M.insert(beat,te)
        made=fill_measure(M,by[b],name)
        decorate(M,made,name,state)
        if b==NBAR: M.rightBarline=m21bar.Barline('final')
        elif b+1 in REH: M.rightBarline=m21bar.Barline('double')
        P.append(M)
    for hn,q0,q1,kind in HAIR:
        if hn!=name: continue
        els=[el for q,el in state['els'] if q0-1e-6<=q<q1-1e-6]
        if len(els)>=2:
            sp=(dynamics.Crescendo if kind=='cresc' else dynamics.Diminuendo)(els[0],els[-1]); state['spanners'].append(sp)
    for sp in state['spanners']: P.insert(0,sp)
    if name=='ASx':
        ENH={'C#':'D-','D#':'E-','E#':'F','F#':'G-','G#':'A-','A#':'B-','B#':'C'}
        for n in P.recurse().notes:
            for p_ in (n.pitches if n.isChord else [n.pitch]):
                w=p_.transpose('M6')
                if w.accidental is not None and w.accidental.alter!=0:
                    FLN=['C','D-','D','E-','E','F','G-','G','A-','A','B-','B']
                    w=pitch.Pitch(midi=w.midi); w.name=FLN[w.pitchClass]; w.octave=None
                    t=pitch.Pitch(FLN[pitch.Pitch(midi=p_.transpose('M6').midi).pitchClass]); t.octave=4
                    mm=p_.transpose('M6').midi
                    while t.midi<mm: t.octave+=1
                    while t.midi>mm: t.octave-=1
                    w=t
                if w.name in ENH:
                    t=pitch.Pitch(ENH[w.name]); t.octave=4
                    while t.midi<w.midi: t.octave+=1
                    while t.midi>w.midi: t.octave-=1
                    w=t
                p_.name=w.name; p_.octave=w.octave
        for ks in P.recurse().getElementsByClass('KeySignature'):
            ks.sharps = 4 if ks.sharps==1 else -5
        P.atSoundingPitch=False
        return P
    P.atSoundingPitch=True
    return P
def build(order=ORDER,title=True,chords_on_piano=True):
    sc=stream.Score()
    md=metadata.Metadata(); md.title='Glória a Deus nas Alturas'; md.composer='Composição: Diego Pacífico'
    sc.insert(0,md)
    first=True
    for nm,pn,ab,inst,cl in order:
        if cl=='grand':
            pref={'Harp':'Hp','Piano':'Pn','PianoRed':'Rd'}[nm]
            R=make_staff(pref+'R',S(pref+'R'),'treble',inst,pn,ab,kind='R',chords=(nm in('Piano','PianoRed') and chords_on_piano),top=first)
            first=False
            Lp=make_staff(pref+'L',S(pref+'L'),'bass',inst,pn,ab,kind='L')
            sc.insert(0,R); sc.insert(0,Lp)
            sg=layout.StaffGroup([R,Lp],name=pn,abbreviation=ab,symbol='brace'); sg.barTogether=True; sc.insert(0,sg)
        else:
            P=make_staff(nm,S(nm),'perc' if cl=='narr' else cl,inst,pn,ab,top=first)
            first=False
            sc.insert(0,P)
    return sc
if __name__=='__main__':
    sc=build()
    out=sys.argv[1] if len(sys.argv)>1 else 'gloria.musicxml'
    sc.write('musicxml',fp=out)
    print('escrito',out,len(sc.parts))
    json.dump(dict(banca_orq=BANCA_FIX,banca_exp=BANCA_EXP,adapt=ADAPT,lowconf=LOWC,narr=NARR,feat=FEAT,feat3=FEAT3,feat4=FEAT4,log4=[list(map(str,x)) for x in LOG4],dialogo=DLG,animadas=ANIM,cues=LYR_CUES,cortes=CUTS,convencoes=ACC_LOUD+ACC_SOFT,destaques=HL,hairpins=len(HAIR)),open('relatorio_build_4.json','w'),ensure_ascii=False,indent=1)
