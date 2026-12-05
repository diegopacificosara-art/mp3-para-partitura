import os
STEMS=os.environ.get('STEMS','stems/htdemucs/audio')   # saída do Demucs (htdemucs) — ver pipeline/02_separar_stems.sh
import torch, torchcrepe, librosa, numpy as np
torch.set_num_threads(4)
y,sr=librosa.load(STEMS+'/vocals.wav',sr=16000,mono=True)
x=torch.tensor(y)[None]
f0,pd=torchcrepe.predict(x,16000,hop_length=160,fmin=100,fmax=1200,model='full',batch_size=512,device='cpu',return_periodicity=True,decoder=torchcrepe.decode.viterbi)
np.save('crepe_f0.npy',f0[0].numpy()); np.save('crepe_pd.npy',pd[0].numpy()); print('ok')
