# Teste de qualidade (depois de produzir a partitura)

Script: `qa/conferir_transcricao.py ORIGINAL PARTITURA.mid --bpm N --compasso 4 [--ref-midi REF.mid] [--limiar 0.80]`

1. **Reproduzir o MIDI**: render sintético (pretty_midi) e render com timbres (MuseScore `-o x.wav`, soundfont MS Basic).
2. **Croma + DTW (Müller)**: cromagrama CQT do original x render, alinhados por DTW → similaridade média e **por compasso**; compassos abaixo do limiar = suspeitos.
3. **Onsets** (mir_eval.onset, ±50 ms): útil em música percussiva/rítmica; pouco confiável em orquestra legato (ver resultado abaixo).
4. **Notas** (mir_eval.transcription, altura ±50 cents, ataque ±50 ms; com e sem fim de nota) contra um MIDI de referência quando existir.
5. **Conferências estruturais** (relatorio.json do engraving): nº de compassos de todas as partes igual; armaduras escritas coerentes com a transposição (Cl/Tpt em Si♭ = +2 sustenidos ou −2 bemóis; Tpa em Fá = +1 sustenido ou −1 bemol; Cb 8ª acima, mesma armadura); extensões dentro do confortável (tabela de instrumentos).
6. **Conferência visual**: `pdftoppm -r 70` de todas as páginas + zoom 150–200 dpi em nomes, claves, letra e finais.
7. Corrigir → repetir até não sobrar compasso suspeito sem explicação.

## Validação do próprio teste (2026-11-20, peça-teste "Glória ao Rei", áudio = render do MuseScore)
| Caso | Croma média | Compassos suspeitos | Notas F (vs MIDI correto) |
|---|---|---|---|
| MIDI correto | 0,936 | nenhum (mín. 0,88 no c. 6) | 1,00 |
| MIDI com erros plantados (c. 10 meio-tom acima; baixo do c. 6 apagado) | 0,899 | **10, 11** (0,60 / 0,70) | 0,85 |
Leitura: o croma por compasso PEGA erro de altura/harmonia (c. 10), com respingo de 1 compasso pelo DTW;
NÃO pega a remoção de uma dobra de baixo (classe de altura continua presente em outras vozes) → baixo e oitavas
precisam de checagem separada (escuta do stem de baixo + comparação de notas). Onsets: F = 0,19 tanto no correto
quanto no errado (só 9 ataques detectados no original legato) → onsets não servem como critério em orquestra lenta.
