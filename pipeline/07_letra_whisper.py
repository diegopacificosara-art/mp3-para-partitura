import os
STEMS=os.environ.get('STEMS','stems/htdemucs/audio')   # saída do Demucs (htdemucs) — ver pipeline/02_separar_stems.sh
from faster_whisper import WhisperModel
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=4)
import librosa
audio,_=librosa.load(STEMS+'/vocals.wav',sr=16000,mono=True)
segs,info=m.transcribe(audio,language='pt',word_timestamps=False,vad_filter=False,beam_size=5,condition_on_previous_text=False)
for s in segs: print(f"{s.start:7.1f} {s.end:7.1f} | {s.text.strip()}",flush=True)
