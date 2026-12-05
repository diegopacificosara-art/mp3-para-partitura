import os; os.makedirs('bp5',exist_ok=True)
import os
STEMS=os.environ.get('STEMS','stems/htdemucs/audio')   # saída do Demucs (htdemucs) — ver pipeline/02_separar_stems.sh
from basic_pitch.inference import predict
import numpy as np
for nm,lo,hi in (('other',60,2500),('bass',30,400)):
    mo,pm,ne=predict(f'{STEMS}/{nm}.wav',minimum_frequency=lo,maximum_frequency=hi,onset_threshold=0.5,frame_threshold=0.3,minimum_note_length=80,multiple_pitch_bends=False)
    pm.write(f'bp5/{nm}.mid'); np.save(f'bp5/{nm}_note.npy',mo['note']); np.save(f'bp5/{nm}_onset.npy',mo['onset'])
    print(nm,len(pm.instruments[0].notes))
