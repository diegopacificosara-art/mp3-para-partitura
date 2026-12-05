# Avisos / Notices

## Código deste repositório / Code in this repository
MIT — ver `LICENSE`. © 2026 Diego Pacífico.

## Ferramentas de terceiros (não incluídas; instale por conta própria)
Cada uma tem a sua licença; consulte os respectivos projetos.

| Ferramenta | Uso aqui | Onde |
|---|---|---|
| **YourMT3 / YourMT3+** (Sungkyun Chang et al.) | transcrição multi-instrumento de áudio → MIDI | https://github.com/mimbres/YourMT3 · https://huggingface.co/spaces/mimbres/YourMT3 · artigo https://arxiv.org/abs/2407.04822 |
| Demucs | separação de fontes | https://github.com/adefossez/demucs |
| Basic Pitch (Spotify) | áudio → MIDI por stem | https://github.com/spotify/basic-pitch |
| torchcrepe / CREPE | f0 da voz | https://github.com/maxrmorrison/torchcrepe |
| faster-whisper | letra / tempos | https://github.com/SYSTRAN/faster-whisper |
| essentia, librosa, music21, pretty_midi, mir_eval | análise, MusicXML, QA | respectivos repositórios |
| MuseScore 4 | engraving (PDF, partes, MIDI) | https://musescore.org |

**YourMT3 não é copiado nem distribuído aqui.** `pipeline/03_yourmt3_setup.sh` baixa o código e o checkpoint do
Space oficial do Hugging Face e `pipeline/03_yourmt3_transcrever.py` apenas o chama. Observação sobre licença no upstream:
o repositório no GitHub (mimbres/YourMT3) declara **GPL-3.0**, enquanto o README do Space no Hugging Face e os
cabeçalhos dos arquivos de código declaram **Apache-2.0**. Confira os termos aplicáveis ao baixar e usar os pesos.
O YourMT3 *não é* uma dependência deste repositório; apenas um passo opcional do pipeline.

## Obras musicais em `examples/` / Musical works in `examples/`
- **Glória a Deus nas Alturas** — composição e letra: Diego Pacífico; arranjo (partitura): Pacífico Ensemble.
- A partitura, as partes, a cifra, o MusicXML e o MIDI em `examples/` foram gerados por este pipeline a partir de uma
  gravação **gerada com Suno** (marca nos metadados do MP3) e são publicados aqui **apenas como demonstração técnica**.
- **Todos os direitos reservados** sobre a composição, a letra e o arranjo. A licença MIT **não** se aplica a esses arquivos.
  Para qualquer uso além de visualização, peça autorização aos autores.
- O áudio original (MP3/WAV) e os stems **não** estão no repositório.
