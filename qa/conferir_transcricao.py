#!/usr/bin/env python3
"""Teste de qualidade: compara a gravação ORIGINAL com o MIDI da partitura.
Uso: python conferir_transcricao.py ORIGINAL.(mp3|wav) PARTITURA.mid [--bpm 72 --compasso 4] [--ref-midi REF.mid]
Mede:
 1. Cromagrama (CQT) do original x render do MIDI, alinhados por DTW -> similaridade média e POR COMPASSO
    (compassos abaixo do limiar = suspeitos de nota/acorde errado).
 2. Onsets (ataques): F-measure mir_eval entre ataques detectados no original e no render (tolerância 50 ms).
 3. Se --ref-midi (ex.: MIDI de referência ou transcrição automática do original), F-measure de NOTAS
    (mir_eval.transcription: altura ±50 cents, ataque ±50 ms) com e sem exigir o fim da nota.
O render do MIDI é sintético (senoides via pretty_midi) — serve para altura/harmonia/ritmo, não para timbre.
"""
import argparse, json, numpy as np, librosa, pretty_midi, mir_eval

SR = 22050; HOP = 512

def chroma(y):
    return librosa.feature.chroma_cqt(y=y, sr=SR, hop_length=HOP)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("original"); ap.add_argument("midi")
    ap.add_argument("--bpm", type=float); ap.add_argument("--compasso", type=int, default=4)
    ap.add_argument("--ref-midi"); ap.add_argument("--limiar", type=float, default=0.80)
    a = ap.parse_args()
    y, _ = librosa.load(a.original, sr=SR, mono=True)
    pm = pretty_midi.PrettyMIDI(a.midi)
    yr = pm.synthesize(fs=SR); yr = yr / (np.abs(yr).max() + 1e-9)
    C1, C2 = chroma(y), chroma(yr)
    D, wp = librosa.sequence.dtw(X=C1, Y=C2, metric="cosine")
    wp = wp[::-1]
    sims = np.array([np.dot(C1[:, i], C2[:, j]) / (np.linalg.norm(C1[:, i]) * np.linalg.norm(C2[:, j]) + 1e-9) for i, j in wp])
    rep = {"similaridade_croma_media": round(float(sims.mean()), 3)}
    # por compasso (tempo do MIDI)
    bpm = a.bpm or pm.estimate_tempo() if not a.bpm else a.bpm
    bar_s = 60.0 / bpm * a.compasso
    t_orig = librosa.frames_to_time(wp[:, 0], sr=SR, hop_length=HOP)
    t_midi = librosa.frames_to_time(wp[:, 1], sr=SR, hop_length=HOP)
    nbars = int(np.ceil(pm.get_end_time() / bar_s))
    porc = []
    for b in range(nbars):
        m = (t_midi >= b * bar_s) & (t_midi < (b + 1) * bar_s)
        if m.any():
            porc.append({"compasso": b + 1, "sim": round(float(sims[m].mean()), 3),
                         "inicio_no_original_s": round(float(t_orig[m].min()), 2)})
    rep["por_compasso"] = porc
    rep["compassos_suspeitos"] = [p["compasso"] for p in porc if p["sim"] < a.limiar]
    # onsets
    o1 = librosa.onset.onset_detect(y=y, sr=SR, units="time", backtrack=False)
    o2 = librosa.onset.onset_detect(y=yr, sr=SR, units="time", backtrack=False)
    # leva os ataques do render para a linha do tempo do original via caminho DTW
    o2_al = np.interp(o2, t_midi[np.argsort(t_midi)], t_orig[np.argsort(t_midi)])
    f, p, r = mir_eval.onset.f_measure(np.sort(o1), np.sort(o2_al), window=0.05)
    rep["onsets"] = {"F": round(f, 3), "P": round(p, 3), "R": round(r, 3), "n_original": len(o1), "n_partitura": len(o2)}
    if a.ref_midi:
        def notes(path):
            q = pretty_midi.PrettyMIDI(path)
            ns = [n for i in q.instruments if not i.is_drum for n in i.notes]
            iv = np.array([[n.start, n.end] for n in ns]); pt = np.array([librosa.midi_to_hz(n.pitch) for n in ns])
            return iv, pt
        ri, rp = notes(a.ref_midi); ei, ep = notes(a.midi)
        P, R, F, _ = mir_eval.transcription.precision_recall_f1_overlap(ri, rp, ei, ep, offset_ratio=None)
        P2, R2, F2, _ = mir_eval.transcription.precision_recall_f1_overlap(ri, rp, ei, ep)
        rep["notas_vs_ref"] = {"F_sem_fim": round(F, 3), "P": round(P, 3), "R": round(R, 3), "F_com_fim": round(F2, 3),
                               "n_ref": len(rp), "n_partitura": len(ep)}
    print(json.dumps(rep, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
