import numpy as np, librosa, essentia.standard as es, json
y,sr=librosa.load('audio.wav',sr=44100,mono=True)
print('dur',len(y)/sr)
# global key
for prof in ['edma','krumhansl','temperley','bgate']:
    k=es.KeyExtractor(profileType=prof)(y.astype(np.float32)); print(prof,k)
# key per 20s window
for t in range(0,int(len(y)/sr),15):
    seg=y[t*sr:(t+20)*sr]
    if len(seg)<sr*8: break
    k=es.KeyExtractor(profileType='edma')(seg.astype(np.float32))
    k2=es.KeyExtractor(profileType='krumhansl')(seg.astype(np.float32))
    print(t,k[:3],k2[:3])
# tempo
r=es.RhythmExtractor2013(method='multifeature')(y.astype(np.float32))
print('essentia bpm',r[0],'conf',r[2])
tempo,beats=librosa.beat.beat_track(y=y,sr=sr,units='time')
print('librosa',tempo)
np.save('beats_es.npy',r[1]); np.save('beats_lb.npy',beats)
