#!/usr/bin/env bash
# Reconstrói a partitura do exemplo "Glória a Deus nas Alturas" a partir dos dados curados (hand.py, harmony.py, grid.py)
# e dos dados derivados do áudio (data/). Requisitos extras (NÃO incluídos no repositório):
#   - o stem instrumental do Demucs do MP3 original:  $GLORIA_STEMS/no_vocals.wav
#       (por padrão data/stems/htdemucs/audio/; gere com pipeline/02_separar_stems.sh)
#   - MuseScore 4 (variável MSCORE), poppler-utils (pdfunite); Chrome/Chromium opcional para capa e cifras em PDF
# Uso: MSCORE=/caminho/AppRun GLORIA_STEMS=/caminho/stems/htdemucs/audio ./run_example.sh [pasta_saida]
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"; ROOT="$(dirname "$HERE")"
OUT="${1:-$PWD/saida}"; mkdir -p "$OUT"; cd "$OUT"
export QT_QPA_PLATFORM=offscreen
: "${MSCORE:?defina MSCORE com o caminho do executável/AppRun do MuseScore 4}"
PY="${PYTHON:-python}"
CHROME="${CHROME:-$(command -v google-chrome || command -v chromium || true)}"
N=Gloria-a-Deus-nas-Alturas_Cantata-de-Natal-2026
G="$ROOT/engraving/gravar_partitura.py"
# 1) orquestração + melodia + letra + cifras  ->  MusicXML (music21)
$PY "$HERE/export5.py" $N.musicxml 2>&1 | grep -v "midi chan" || true
# 2) redução vocal (solista, coral infantil, narração e piano de ensaio)
$PY "$HERE/vocal5.py" ${N}_vocal.musicxml 2>&1 | grep -v "midi chan" || true
# 3) engraving no MuseScore 4: partitura geral A3, 27 partes A4, .mscz/.musicxml/.mid/.wav
QUEBRAS=10,18,20,28,35,37,42,45,53,58,68,74,83,92,100,109,113,125,133,141   # quebras de página nas partes
rm -rf eng eng_vocal; mkdir -p eng eng_vocal
$PY "$G" $N.musicxml eng --subtitulo "Cantata de Natal 2026" --arranjo "Arranjo: Pacífico Ensemble" --quebras-partes $QUEBRAS
$PY "$G" ${N}_vocal.musicxml eng_vocal --subtitulo "Cantata de Natal 2026" --arranjo "Arranjo: Pacífico Ensemble"
"$MSCORE" -S "$ROOT/engraving/estilo-full-score-A3-sp14.mss" -o eng/full_sp14.pdf eng/$N.mscz >/dev/null 2>&1
"$MSCORE" -S "$ROOT/engraving/estilo-parte-A4.mss" -o eng_vocal/vocal_A4.pdf eng_vocal/${N}_vocal.mscz >/dev/null 2>&1
# 4) capa (HTML -> PDF no Chrome) + partitura geral
if [ -n "$CHROME" ]; then
  "$CHROME" --headless --no-sandbox --disable-gpu --no-pdf-header-footer --print-to-pdf=eng/capa.pdf "file://$HERE/capa.html" >/dev/null 2>&1
  pdfunite eng/capa.pdf eng/full_sp14.pdf 01_Partitura-geral.pdf
else
  cp eng/full_sp14.pdf 01_Partitura-geral.pdf
fi
# 5) cifras e análise harmônica (.md/.html)
$PY "$HERE/cifras5.py"
echo "Pronto: $OUT"
