import os
STEMS=os.environ.get('STEMS','stems/htdemucs/audio')   # saída do Demucs (htdemucs) — ver pipeline/02_separar_stems.sh
import numpy as np, librosa, sys, json
f=np.load('crepe_f0.npy'); p=np.load('crepe_pd.npy')
m=librosa.hz_to_midi(np.maximum(f,1)); t=np.arange(len(f))*0.01
v=librosa.load(STEMS+'/vocals.wav',sr=16000,mono=True)[0]
rms=librosa.feature.rms(y=v,frame_length=640,hop_length=160)[0][:len(f)]
rdb=20*np.log10(rms+1e-9)
def segments(lo,hi,pth=0.4,minlen=0.06):
    out=[];cur=None
    for i in range(int(lo*100),min(int(hi*100),len(f))):
        ok=p[i]>pth and rdb[i]>-45
        q=int(round(m[i])) if ok else None
        if cur is not None and q is not None and abs(m[i]-cur['ref'])<0.6:
            cur['e']=t[i]; cur['vals'].append(m[i])
        else:
            if cur is not None and cur['e']-cur['s']>=minlen: out.append(cur)
            cur={'s':t[i],'e':t[i],'ref':m[i],'vals':[m[i]]} if q is not None else None
    if cur is not None and cur['e']-cur['s']>=minlen: out.append(cur)
    for c in out: c['pitch']=float(np.median(c['vals']))
    return out
if __name__=='__main__':
    lo,hi=float(sys.argv[1]),float(sys.argv[2])
    S=segments(lo,hi)
    print(' '.join(f"{librosa.midi_to_note(int(round(c['pitch'])),unicode=False)}{'' if abs(c['pitch']-round(c['pitch']))<0.3 else '?'}@{c['s']:.2f}/{c['e']-c['s']:.2f}" for c in S))
