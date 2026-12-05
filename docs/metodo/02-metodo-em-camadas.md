# Método de transcrição em camadas (10 passos) — com comandos no ambiente

Ambiente: um venv Python com (music21, librosa, essentia, basic-pitch, demucs, mir_eval);
MuseScore 4 headless: `QT_QPA_PLATFORM=offscreen $MSCORE`;
YourMT3+: venv separado, script `pipeline/03_yourmt3_transcrever.py`.
Pasta de trabalho por música: uma pasta por música (audio/, stems/, midi/, partitura/, notas.md).

| # | Passo | O que faço | Ferramentas | Saída |
|---|---|---|---|---|
| 1 | Analisar a gravação completa | Etapa A (01-protocolo): duração, tom, BPM, compasso, forma, instrumentos, vozes. Escuta integral antes de qualquer nota | ffprobe, essentia, librosa, ouvido | `notas.md` seção A + 1ª resposta a quem pediu a partitura |
| 2 | Dividir em trechos | Mapa de compassos (grade de tempo: beat/downbeat tracking + correção manual) e seções de 4/8/16 compassos; cortar áudio por seção | librosa beat_track, ffmpeg | `mapa-compassos.csv` (compasso → tempo em s) |
| 3 | Identificar instrumentos | Por família e registro, por seção; quem entra/sai e quando | escuta + espectrograma + EQ | tabela instrumentação x seção |
| 4 | Separar fontes | `demucs -n htdemucs` (voz/bateria/baixo/outros) ou `--two-stems=vocals`; htdemucs_6s só se houver piano/violão (testado: NÃO separa famílias orquestrais) | Demucs | stems/*.wav |
| 5 | Transcrever cada camada | Rascunho automático por stem (Basic Pitch p/ linhas únicas; YourMT3+ p/ mistura com rótulo de instrumento) → CORREÇÃO por ouvido, seção a seção: melodia → baixo → harmonia → contracantos → vozes internas | basic-pitch, YourMT3+, ouvido | midi/<camada>.mid corrigido |
| 6 | Reconstruir a harmonia | Baixo + melodia + terça → qualidade; inversões pelo baixo; cifra + graus romanos por compasso | music21 (chordify/romanNumeral) + ouvido | cifras.md / chord symbols no MusicXML |
| 7 | Reconstruir os ritmos | Quantizar na grade do passo 2 (não confiar na importação crua de MIDI: ver Lele Liu/PM2S); escolher a escrita mais legível (ligaduras no meio do compasso, tercinas) | music21 quantize + revisão | ritmos limpos |
| 8 | Organizar por compassos | Montar as partes em music21 em ALTURA REAL, com compasso, armadura, dinâmicas, articulações, letra | music21 | score.musicxml |
| 9 | Partitura geral | `python engraving/gravar_partitura.py score.musicxml saida --capa --subtitulo ... --arranjo ...` → full score A3 + partes A4 + MIDI + WAV | MuseScore 4 CLI, LilyPond (capa) | PDFs, MusicXML, MIDI |
| 10 | Comparar com o MP3 | `python qa/conferir_transcricao.py original.mp3 saida/x.mid --bpm N --ref-midi rascunho.mid` → similaridade de croma por compasso + onsets + F de notas; reescutar compassos suspeitos; corrigir e repetir 8–10 | librosa (croma CQT + DTW), mir_eval | relatório de QA + lista de compassos a revisar |

Regras: se duas notas simultâneas não se distinguem → não escolher no chute: isolar (stem/EQ/8ª acima/desacelerar),
comparar hipóteses por croma, e se persistir marcar **confiança baixa** com as hipóteses no `notas.md` e perguntar.
Nunca inventar notas, compassos ou instrumentos para preencher lacunas.
