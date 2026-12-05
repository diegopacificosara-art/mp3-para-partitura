# Protocolo de análise de MP3 (antes de escrever qualquer nota)

Regra de ouro: **reconhecer a música ≠ transcrever**. Saber o nome/letra não é ter as notas. Nada vai para a
partitura sem ter sido ouvido/medido; trecho duvidoso recebe marca de confiança (ver 03-escala-de-confianca.md).

## Etapa A — Análise geral (máquina + ouvido)
| Item | Como medir | Ferramenta no ambiente |
|---|---|---|
| Duração, taxa, canais | `ffprobe` | ffmpeg |
| Tonalidade provável | perfil de croma (Krumhansl/EDMA) em 2 algoritmos; conferir ouvindo cadências e o baixo final | essentia `KeyExtractor`, librosa chroma |
| Andamento (BPM) e variações | beat tracking; comparar 2 algoritmos; checar metade/dobro | essentia `RhythmExtractor2013`, librosa `beat_track` |
| Fórmula de compasso | ouvir acentos/downbeats + regência; 6/8 x 3/4 x 2/4 decide-se no ouvido | ouvido (máquina só sugere) |
| Estrutura (intro, estrofes, refrão, ponte, interlúdios, final) | matriz de auto-similaridade do croma + marcação manual de seções (seções mudam a cada 4/8/16/32 compassos) | librosa `recurrence_matrix` |
| Instrumentos e camadas | escuta por faixas de frequência (EQ), separação (Demucs), espectrograma | demucs, librosa |
| Vozes / coro | presença de formantes e letra; solista x coro (uníssono x SATB) | escuta + stem "vocals" |

## Etapa B — Análise instrumental (camada por camada)
Ordem de escuta (Composer Code, Benetos): **melodia → baixo → harmonia (terça define a qualidade) → contracantos → vozes internas → percussão/ritmo**.
Para cada camada registrar: quem toca (família → instrumento), registro, entradas/saídas (compasso), função (melodia, dobra, pedal, contracanto, preenchimento).
Distinções de timbre que exigem cuidado (conhecimento geral de orquestração; confirmar em Rimsky-Korsakov/Berlioz):
- **Trompa x trombone**: trompa = som redondo, velado, ataque macio, campana para trás; trombone = mais direto e brilhante no f, ataque mais definido, glissando possível; no p os dois se aproximam → usar registro e contexto (trompa costuma fazer pedais e contracantos no médio).
- **Viola x violino**: viola = timbre mais escuro/nasal, especialmente na corda Dó; se a linha desce abaixo de Sol3 não é violino.
- **Clarinete x oboé**: oboé = som de palheta dupla, nasal, rico em harmônicos ímpares e pares, penetrante; clarinete = som mais puro/oco no grave (chalumeau, predominam harmônicos ímpares), aveludado no médio.
- **Contrabaixo x violoncelo**: contrabaixo soa 8ª abaixo do escrito; dobra de cello+baixo em 8ª é o padrão.
Regra: se duas hipóteses de timbre continuarem possíveis, escrever ambas como hipótese e perguntar a quem pediu a partitura.

## Etapa C — Transcrição musical
Reconstruir por compasso: alturas, durações, pausas, ligaduras, articulações, acentos, dinâmicas, fraseado, acordes e inversões
(inversão = nota do baixo: fundamental / 3ª = 1ª inv. / 5ª = 2ª inv. / 7ª = 3ª inv.).
- Ritmo primeiro (ataques na grade de compassos), alturas depois (Berklee).
- Escrever em ALTURA REAL (concert pitch) no modelo; a transposição para Si♭/Fá/Mi♭ é feita só na saída (music21 `atSoundingPitch=True` → MusicXML com `<transpose>`; conferido no teste de engraving).
- Acordes ambíguos: no máx. ~10 min; depois registrar as hipóteses e marcar confiança média/baixa (não escolher no chute).

## Formato da PRIMEIRA resposta quando chegar um MP3
```
🎧 [Nome do arquivo] — análise inicial (nenhuma nota escrita ainda)
1. O que identifiquei: duração __; tom provável __ (confiança __); andamento ≈ __ bpm; compasso __; forma: Intro (0:00–) | A | B | ...
2. Instrumentos reconhecidos (com confiança): ...
3. Precisam de análise adicional: ... (por quê: mascaramento, reverb, dobra em uníssono, timbre ambíguo)
4. Pode ser transcrito com segurança agora: ... (ex.: melodia do solista 0:12–0:48; baixo do refrão)
5. Ferramentas que vou usar: Demucs (stems), Basic Pitch/YourMT3 (rascunho MIDI), cromagrama/DTW (conferência), MuseScore (partitura)
6. Plano: passos do método em camadas, o que entrego e em que ordem; perguntas para você (ex.: quantos cantores/instrumentos reais, tom desejado)
```
