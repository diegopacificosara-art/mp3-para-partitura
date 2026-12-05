#!/usr/bin/env python3
"""Pipeline RASCUNHO audio -> analise + MIDI por stem (+ MusicXML/PDF opcional).
Uso: python 00_rascunho_pipeline.py arquivo.wav saida_dir
Tudo que sai daqui e HIPOTESE para revisao humana, nao partitura final.
Etapas: demucs (stems) -> librosa/essentia (tom, andamento) -> basic-pitch (MIDI por stem)
        -> music21 (MIDI -> MusicXML quantizado) -> musicxml2ly/lilypond (PDF)
"""
import sys, subprocess, pathlib, json
import numpy as np, librosa

src = pathlib.Path(sys.argv[1]); out = pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)

# 1) separacao de fontes (htdemucs: vocals/drums/bass/other)
subprocess.run([sys.executable, "-m", "demucs", "-n", "htdemucs", "--device", "cpu", "-o", str(out / "stems"), str(src)], check=True)
stem_dir = out / "stems" / "htdemucs" / src.stem

# 2) tom e andamento (essentia KeyExtractor se disponivel; librosa como segunda opiniao)
rel = {}
y, sr = librosa.load(str(src), sr=22050)
tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
rel["librosa_tempo_bpm"] = float(np.atleast_1d(tempo)[0])
try:
    import essentia.standard as es
    a = es.MonoLoader(filename=str(src), sampleRate=44100)()
    k, s, strength = es.KeyExtractor()(a)
    rel["essentia_tom"] = f"{k} {s}"; rel["essentia_forca"] = float(strength)
    rel["essentia_bpm"] = float(es.RhythmExtractor2013()(a)[0])
except Exception as e:
    rel["essentia_erro"] = str(e)

# 3) audio -> MIDI por stem (basic-pitch e polifonico mas gera notas espurias: harmonicos, oitavas)
from basic_pitch.inference import predict
for stem in ["vocals", "bass", "other"]:
    wav = stem_dir / f"{stem}.wav"
    if not wav.exists(): continue
    _, midi, ev = predict(str(wav))
    midi.write(str(out / f"{src.stem}_{stem}.mid")); rel[f"notas_{stem}"] = len(ev)

(out / "relatorio.json").write_text(json.dumps(rel, indent=2, ensure_ascii=False))
print(json.dumps(rel, indent=2, ensure_ascii=False))

# 4) MIDI -> MusicXML (music21) -> PDF (LilyPond)
from music21 import converter
for mid in out.glob("*.mid"):
    sc = converter.parse(str(mid))            # quantizacao padrao do music21 (aprox.)
    xml = mid.with_suffix(".musicxml"); sc.write("musicxml", str(xml))
    try:
        subprocess.run(["musicxml2ly", str(xml), "-o", str(mid.with_suffix(".ly"))], check=True, capture_output=True)
        subprocess.run(["lilypond", "-o", str(mid.with_suffix("")), str(mid.with_suffix(".ly"))], check=True, capture_output=True)
    except Exception as e:
        print("PDF falhou para", mid.name, e)
