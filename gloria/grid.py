import numpy as np, json, os
# batidas (essentia RhythmExtractor2013) do áudio original; gerado por pipeline/01_analise_geral.py
DATA=os.environ.get('GLORIA_DATA',os.path.join(os.path.dirname(os.path.abspath(__file__)),'data'))
B=np.load(os.path.join(DATA,'beats_es.npy'))
# (start_time or tracker_idx, nbars, mode) ; mode 'lin' = linear, 'trk' = use tracker beats (idx stepping 4)
ANCH=[('trk',0,11),('trk',44,10),('trk',84,16),('lin',75.14,8),('trk',181,29),('lin',146.38,8),('lin',161.88,6),('trk',346,12),('trk',394,38),
      ('lin',269.13,6),('lin',281.91,4)]
END=291.98
def build():
    starts=[]
    for i,(mode,a,n) in enumerate(ANCH):
        t0=a if mode=='lin' else float(B[a])
        nxt=ANCH[i+1] if i+1<len(ANCH) else None
        t1=END if nxt is None else (nxt[1] if nxt[0]=='lin' else float(B[nxt[1]]))
        if mode=='lin':
            for k in range(n): starts.append(t0+(t1-t0)*k/n)
        else:
            for k in range(n):
                idx=a+4*k
                starts.append(float(B[idx]))
    starts.append(END)
    return np.array(starts)
BARS=build()
NB=len(BARS)-1
def beat_times(b):
    """4 beat times + end for bar b (0-based); within tracker spans use tracker beats"""
    t0,t1=BARS[b],BARS[b+1]
    cand=B[(B>=t0-0.06)&(B<t1-0.06)]
    if len(cand)==4 and abs(cand[0]-t0)<0.06:
        return list(cand)+[t1]
    return [t0+(t1-t0)*k/4 for k in range(4)]+[t1]
def t2q(t):
    """time -> absolute quarter position (bar*4+beat frac)"""
    b=int(np.searchsorted(BARS,t,side='right')-1); b=min(max(b,0),NB-1)
    bt=beat_times(b)
    for k in range(4):
        if t<bt[k+1] or k==3:
            return b*4+k+(t-bt[k])/(bt[k+1]-bt[k])
def q2t(q):
    b=int(q//4); b=min(max(b,0),NB-1); bt=beat_times(b); k=int(q-b*4); k=min(k,3); fr=q-b*4-k
    return bt[k]+fr*(bt[k+1]-bt[k])
if __name__=='__main__':
    print(NB)
    d=np.diff(BARS)
    for i in range(NB): print(i+1, round(BARS[i],2), round(240/d[i],1), end=' | ')
