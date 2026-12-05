# MP3 → partitura orquestral

🇧🇷 Português · [🇬🇧 English below](#english)

Pipeline e estudo de caso para transformar uma gravação em MP3 em **partitura orquestral**: análise do áudio,
transcrição para MIDI, arranjo/orquestração em código, e geração de **MusicXML, partitura geral em PDF e uma parte
em PDF para cada músico**, com um teste de qualidade que compara a partitura com o áudio original.

O exemplo completo é **“Glória a Deus nas Alturas”** (Cantata de Natal 2026, composição de Diego Pacífico, arranjo
Pacífico Ensemble): 148 compassos em 4/4, 29 pautas, partitura geral de 37 páginas A3 e 27 partes individuais
transpostas, redução vocal (solista, coral infantil, narração e piano de ensaio) e cifras com análise harmônica.

> **Este projeto foi construído com o Grok Bot.** Os scripts, o método e as conferências foram escritos, executados e
> iterados por um agente de IA no [Grok Bot](https://grok.com) (o agente “Maestro”), a partir dos pedidos de Diego
> Pacífico: o agente roda as ferramentas na máquina, lê os resultados, corrige o código, renderiza as páginas em imagem
> e as inspeciona antes de entregar.

![Primeira página da partitura geral](examples/gloria-a-deus-nas-alturas/img/grade_c1-7-02.png)

## O que o projeto faz — e o que não faz

**Faz (automatizado, scripts em `pipeline/`):**
- Análise geral do áudio: tom (essentia, 4 perfis), andamento e batidas (essentia + librosa) — `01_analise_geral.py`.
- Separação de fontes com Demucs (`htdemucs`) — `02_separar_stems.sh`.
- Transcrição áudio → MIDI com **YourMT3+** (misto) — `03_yourmt3_transcrever.py` — e com **Basic Pitch** por stem
  (baixo e “outros”) — `04_basic_pitch_stems.py`.
- Altura (f0) da voz e de outros stems com CREPE — `05_f0_voz_crepe.py`, `05b_f0_outros_crepe.py`; segmentação em notas — `06_segmentos_voz.py`.
- Letra e tempos com faster-whisper — `07_letra_whisper.py`.
- **Engraving** com music21 + MuseScore 4 (modo headless): partitura geral A3 transposta, uma parte A4 por instrumento
  (pausas multicompasso, transposições), `.mscz`, MusicXML, MIDI e WAV de conferência — `engraving/gravar_partitura.py`.
- **Teste de qualidade**: cromagrama (CQT) do original × render do MIDI, alinhados por DTW, com similaridade **por compasso**
  e F-measure de ataques/notas (mir_eval) — `qa/conferir_transcricao.py`.

**É feito à mão / por código de arranjo (específico da música, em `gloria/`):**
- A **melodia** (`hand.py`) e a **cifra** (`harmony.py`) foram escritas a partir das medições (croma, CREPE, Basic Pitch,
  Whisper) e corrigidas manualmente; cada trecho tem confiança alta/média/baixa e os de baixa confiança vêm marcados na partitura.
- A **grade de compassos** (`grid.py`) ancora os compassos nas batidas medidas do áudio (`gloria/data/beats_es.npy`).
- A **orquestração** (`build_score.py`, `orq2.py`, `orq3.py`, `orq5.py`) é código que escreve as partes de cada instrumento
  (sopros, metais, percussão, cordas, harpa, celesta…) sobre melodia e cifra. **Isso é arranjo, não transcrição**: a gravação
  de origem é um mix estéreo gerado por IA, sem partes orquestrais separadas. No último passo (`orq5.py`) o piano passa a
  vir da transcrição do stem instrumental (Basic Pitch) e os silêncios do áudio são respeitados; o coro (c. 29–35) não foi mexido.

**Não faz:** não é um conversor de um clique; o resultado é uma **reconstrução** que precisa de revisão musical humana.
Instrumentos que não aparecem no áudio (p.ex. sleigh bells, celesta, harpa, tímpanos) não podem ser transcritos dele —
são escolhas de arranjo. O método (`docs/metodo/`) tem etapas de escuta e revisão por pessoas; um agente de IA não “ouve”: ele mede.

### Qualidade medida (exemplo, render × gravação)
Do relatório da entrega final: croma médio por compasso **0,924** e **85,9 %** dos quadros da melodia cantada na mesma
nota (±70 cents, CREPE × partitura). O render usa síntese simples (sem timbres reais) e a referência é uma gravação gerada
por IA; as medidas servem para achar compassos suspeitos e comparar versões, não como prova de fidelidade.

## Como o Grok Bot é usado aqui

| Papel do agente (Grok Bot) | Onde aparece |
|---|---|
| Escreve e roda os scripts de análise, transcrição, engraving e QA | `pipeline/`, `engraving/`, `qa/` |
| Mantém o método e as regras (“nunca inventar notas”, confiança por trecho, checklist) | `docs/metodo/` |
| Escreve melodia/cifra a partir das medições e o código de orquestração, versão a versão | `gloria/` |
| Verifica o resultado: abre os PDFs, converte páginas em PNG, confere compassos, claves e transposições | `docs/metodo/05-checklist-de-entrega.md` |
| Relata incertezas em vez de escondê-las | `examples/…/03_cifras-e-analise.md` |

## Fluxo (pipeline)

```
MP3 ─► 01 análise (tom, BPM, batidas)
   └─► 02 Demucs (stems) ─► 03 YourMT3+ / 04 Basic Pitch (MIDI) ─► 05/06 CREPE (melodia) ─► 07 Whisper (letra)
                                   │
                  melodia + cifra + grade de compassos (curadoria)   ← gloria/hand.py, harmony.py, grid.py
                                   │
                  orquestração em código (music21) ─► MusicXML      ← gloria/orq*.py, export5.py
                                   │
                  engraving (MuseScore 4) ─► PDF geral A3 + partes A4 + MIDI + MusicXML   ← engraving/
                                   │
                  QA (croma + DTW por compasso, ataques, melodia) ─► corrigir e repetir     ← qa/, gloria/qa5.py
```

## Como rodar

Requisitos: Linux, Python 3.12, `ffmpeg`, `poppler-utils`, [MuseScore 4](https://musescore.org) (AppImage extraído ou instalado),
Chrome/Chromium opcional (capa em PDF).

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt            # torch CPU: pip install torch --index-url https://download.pytorch.org/whl/cpu
export MSCORE=/caminho/para/mscore         # ex.: .../squashfs-root/AppRun ; QT_QPA_PLATFORM=offscreen já é aplicado
```

**1. Analisar e transcrever um MP3 seu** (passos genéricos; cada script lê `audio.wav` ou `$STEMS`):
```bash
ffmpeg -i musica.mp3 audio.wav
python pipeline/01_analise_geral.py                    # tom, BPM, batidas -> beats_es.npy
./pipeline/02_separar_stems.sh audio.wav stems
export STEMS=stems/htdemucs/audio
python pipeline/04_basic_pitch_stems.py && python pipeline/05_f0_voz_crepe.py
# YourMT3+ (ambiente separado, não incluído; ver NOTICE.md)
YMT3_HOME=~/yourmt3 ./pipeline/03_yourmt3_setup.sh
cp pipeline/03_yourmt3_transcrever.py ~/yourmt3/space/
~/yourmt3/venv/bin/python ~/yourmt3/space/03_yourmt3_transcrever.py audio.wav midi/
```

**2. Gerar a partitura a partir de um MusicXML** (qualquer música):
```bash
python engraving/gravar_partitura.py minha.musicxml saida/ --subtitulo "..." --arranjo "Arranjo: ..." [--capa]
python qa/conferir_transcricao.py audio.wav saida/minha.mid --bpm 100        # teste de qualidade
```

**3. Reconstruir o exemplo “Glória a Deus nas Alturas”** a partir do código de arranjo:
```bash
export GLORIA_STEMS=/caminho/stems/htdemucs/audio   # precisa de no_vocals.wav do MP3 original (não incluído)
./gloria/run_example.sh saida_gloria/
```
O MP3 original e os stems **não** estão no repositório. Sem eles, use os resultados prontos em `examples/`.
O passo de orquestração foi reexecutado a partir desta árvore e o MusicXML gerado é idêntico ao da entrega, exceto IDs aleatórios internos (verificado com o stem original). O `run_example.sh` completo foi executado nesta árvore: 37 páginas na partitura geral, 27 partes e 15 páginas na partitura vocal.

## Exemplos de saída — `examples/gloria-a-deus-nas-alturas/` (≈3,4 MB)

| Arquivo | Conteúdo |
|---|---|
| `01_partitura-geral.pdf` | capa + partitura geral A3 transposta (37 p.) |
| `02_partitura-vocal_A4.pdf` | solista, coral infantil, narração e piano de ensaio (15 p.) |
| `partes/` | 5 das 27 partes: Flautas 1–2, Trompas 1–2 em Fá, Piano, Violinos I, Coral infantil |
| `03_cifras-e-analise.pdf/.md` | forma, cifras por meio compasso, confiança por trecho |
| `orquestra.mxl`, `vocal.mxl` | MusicXML compactado (abre no MuseScore, Finale, Dorico…) |
| `orquestra.mid`, `vocal.mid` | MIDI |
| `img/` | páginas de amostra em PNG |

> Os exemplos são **obras de Diego Pacífico / Pacífico Ensemble, todos os direitos reservados**, publicados como demonstração técnica
> (veja `NOTICE.md`). O código é MIT; as obras não.

## Estrutura

```
pipeline/    análise, separação, transcrição (YourMT3+, Basic Pitch), f0, letra
engraving/   gravar_partitura.py (MuseScore 4 headless) + estilos .mss
qa/          conferir_transcricao.py (croma + DTW por compasso, onsets, notas)
gloria/      código específico do exemplo: melodia, cifra, grade, orquestração, export, redução vocal, cifras
docs/metodo/ método em camadas, escala de confiança, teste de qualidade, checklist de entrega
examples/    saídas prontas de “Glória a Deus nas Alturas”
```

## Limitações conhecidas
- `gloria/orq2.py → orq3.py → orq5.py` formam uma cadeia de refinamentos (cada arquivo importa o anterior); é o código real que gerou a entrega, não um módulo reescrito.
- `hand.py` cita `cells.py` (tabelas de croma por colcheia), que não está incluído; os dados resultantes já estão na melodia.
- O MusicXML exportado pelo MuseScore (`.mxl` em `examples/`) não é reimportado pelo music21 (erro de tipo de nota nas pautas de percussão/narração); abre normalmente no MuseScore.
- YourMT3+ roda em CPU e é lento; `gravar_partitura.py` assume MuseScore 4 e um número de partes/estilos como os do exemplo.

---

<a name="english"></a>
# English

**MP3 → orchestral score.** A pipeline and a worked case study that turns a recording into an **orchestral score**: audio
analysis, audio-to-MIDI transcription, code-driven arrangement/orchestration, and export to **MusicXML, a full-score PDF and one PDF part per
player**, plus a quality test that compares the score to the original audio.

The complete example is **“Glória a Deus nas Alturas”** (Christmas Cantata 2026; composition: Diego Pacífico, arrangement:
Pacífico Ensemble): 148 bars in 4/4, 29 staves, a 37-page A3 full score, 27 transposed individual parts, a vocal reduction
(soloist, children's choir, narrator, rehearsal piano) and chord/harmony analysis.

> **Built with Grok Bot.** The scripts, the method and the checks were written, run and iterated by an AI agent in
> [Grok Bot](https://grok.com) (the “Maestro” agent) from Diego Pacífico's requests: the agent runs the tools on its machine,
> reads results, fixes code, renders pages to images and inspects them before delivering.

### What it does — and doesn't
**Automated (`pipeline/`, `engraving/`, `qa/`):** key/tempo/beat analysis (essentia, librosa); stem separation (Demucs
`htdemucs`); audio→MIDI with **YourMT3+** (mixed audio) and **Basic Pitch** (per stem); f0 tracking with CREPE; lyrics/timing with
faster-whisper; **engraving** via music21 + headless MuseScore 4 (transposed A3 full score, A4 parts, `.mscz`, MusicXML,
MIDI, WAV); and a **quality test** (CQT chroma of the original vs. a render of the MIDI, DTW-aligned, similarity per bar, onset/note
F-measure with mir_eval).

**Hand-made / arrangement code (song-specific, `gloria/`):** the melody (`hand.py`) and chord chart (`harmony.py`) were written from the measurements and
manually corrected, with per-passage high/medium/low confidence; the bar grid (`grid.py`) is anchored on the measured beats;
the **orchestration** (`build_score.py`, `orq2/3/5.py`) is code that writes each instrument's part. **That is arrangement, not
transcription** — the source is an AI-generated stereo mix with no separate orchestral stems. In the last step the piano is
taken from a Basic Pitch transcription of the instrumental stem and the recording's silences are respected.

**Not a one-click converter.** The output is a *reconstruction* that needs human musical review. Instruments that
aren't audible in the source (e.g. sleigh bells, celesta, harp, timpani) can't be transcribed from it.

**Measured quality (example, render vs. recording):** mean per-bar chroma similarity 0.924; 85.9 % of sung-melody frames on
the same pitch (±70 cents, CREPE vs. score). Simple synthesis, AI-generated reference: useful to find suspect bars and compare versions.

### Run it
See the commands in the Portuguese section above (`pip install -r requirements.txt`, set `MSCORE`, then `pipeline/`,
`engraving/gravar_partitura.py`, `qa/conferir_transcricao.py`, `gloria/run_example.sh`). The original MP3 and Demucs stems are **not** included;
use the finished files in `examples/` instead.

### Examples — `examples/gloria-a-deus-nas-alturas/` (~3.4 MB)
Full score PDF (37 p.), vocal score (15 p.), 5 sample parts (of 27), chords & analysis, compressed MusicXML (`.mxl`), MIDI, sample page images.
These are works by Diego Pacífico / Pacífico Ensemble, **all rights reserved**, shown as a technical demo; the MIT license covers the code only.

### Credits & licenses
Code: MIT (© 2026 Diego Pacífico). Third-party tools are **not vendored**; **YourMT3** is linked, not copied — see `NOTICE.md`
(including the upstream's GPL-3.0 on GitHub vs. Apache-2.0 on its Hugging Face Space).
