# QA na altura ORIGINAL (comp. 1–35 -2 semitons) e no tempo real do áudio (grade de compassos)
import os, sys, json, numpy as np, librosa, pretty_midi
sys.argv=[sys.argv[0]]
from export5 import *
from grid import q2t, BARS
PROG={'Fl':73,'Ob':68,'Cl':71,'ASx':65,'Fg':70,'Hn12':60,'Hn34':60,'Tpt':56,'Tbn':57,'Tba':58,'Timp':47,'Camp':14,'Glk':9,
 'HpR':46,'HpL':46,'CelR':8,'PnR':0,'PnL':0,'Sol':52,'Cor':52,'Vn1':48,'Vn2':48,'Va':48,'Vc':48,'Cb':48}
def mk(names,path):
    pm=pretty_midi.PrettyMIDI()
    for nm in names:
        if nm not in STAVES: continue
        ins=pretty_midi.Instrument(program=PROG.get(nm,0),name=nm)
        for e in normalize(S(nm)):
            b=int(e['q']//4)+1; sh=-semi(b)
            t0=q2t(e['q']); t1=q2t(min(e['q']+e['dur'],Q(149)-1e-3))
            for m in e['m']: ins.notes.append(pretty_midi.Note(velocity=80,pitch=m+sh,start=t0,end=max(t1,t0+0.05)))
        pm.instruments.append(ins)
    pm.write(path); return pm
pmf=mk([k for k in PROG],'qa5_full.mid'); pmv=mk(['Cor','Sol'],'qa5_vocal.mid')
SR=22050;HOP=512
y,_=librosa.load(os.environ.get('GLORIA_AUDIO','audio.wav'),sr=SR)
def chroma(x): return librosa.feature.chroma_cqt(y=x,sr=SR,hop_length=HOP)
yr=pmf.synthesize(fs=SR); yr=yr/(np.abs(yr).max()+1e-9)
n=min(len(y),len(yr)); C1=chroma(y[:n]); C2=chroma(yr[:n])
ft=librosa.frames_to_time(np.arange(C1.shape[1]),sr=SR,hop_length=HOP)
per=[]
for b in range(148):
    m=(ft>=BARS[b])&(ft<BARS[b+1])
    a=C1[:,m].mean(1); c=C2[:,m].mean(1)
    per.append(float(a@c/(np.linalg.norm(a)*np.linalg.norm(c)+1e-9)))
per=np.array(per)
# melodia: CREPE do stem vocal x notas cantadas
f0=np.load(os.path.join(os.environ.get('GLORIA_DATA','data'),'crepe_f0.npy')); pd=np.load(os.path.join(os.environ.get('GLORIA_DATA','data'),'crepe_pd.npy')); tt=np.arange(len(f0))*0.01
ref=np.zeros(len(f0))
for ins in pmv.instruments:
    for nt in ins.notes: ref[(tt>=nt.start)&(tt<nt.end)]=nt.pitch
ok=(pd>0.6)&(ref>0)&(f0>0)
mid=librosa.hz_to_midi(f0[ok]); d=mid-ref[ok]
exact=np.mean(np.abs(d)<=0.7); octv=np.mean(np.abs(((d+6)%12)-6)<=0.7)
voiced_cov=np.mean(ref[(pd>0.6)&(f0>0)]>0)
low=[(i+1,round(v,2)) for i,v in enumerate(per) if v<0.80]
rep=dict(croma_por_compasso_media=round(float(per.mean()),3),croma_mediana=round(float(np.median(per)),3),
 compassos_abaixo_0_80=low,melodia_quadros_mesma_nota=round(float(exact),3),melodia_mesma_classe_de_altura=round(float(octv),3),
 cobertura_voz_detectada=round(float(voiced_cov),3))
json.dump(dict(rep,por_compasso=[round(v,3) for v in per]),open('qa5_relatorio.json','w'),indent=1,ensure_ascii=False)
print(json.dumps(rep,ensure_ascii=False))
