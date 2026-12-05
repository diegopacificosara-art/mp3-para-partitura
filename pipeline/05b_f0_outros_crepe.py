import os; os.makedirs('bp5',exist_ok=True)
import os
STEMS=os.environ.get('STEMS','stems/htdemucs/audio')   # saída do Demucs (htdemucs) — ver pipeline/02_separar_stems.sh
import torch, torchcrepe, librosa, numpy as np, sys
torch.set_num_threads(6)
y,sr=librosa.load(STEMS+'/other.wav',sr=16000,mono=True)
F=[];P=[]; L=16000*20
for s in range(0,len(y),L):
    x=torch.tensor(y[s:s+L])[None]
    with torch.no_grad():
        f0,pd=torchcrepe.predict(x,16000,hop_length=160,fmin=120,fmax=2000,model='full',batch_size=128,device='cpu',return_periodicity=True,decoder=torchcrepe.decode.viterbi,pad=True)
    n=int(np.ceil(len(y[s:s+L])/160)); F.append(f0[0].numpy()[:n]); P.append(pd[0].numpy()[:n]); print(s/16000,flush=True)
np.save('bp5/other_f0.npy',np.concatenate(F)); np.save('bp5/other_pd.npy',np.concatenate(P)); print('ok')
