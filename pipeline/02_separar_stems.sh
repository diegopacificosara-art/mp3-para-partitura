#!/usr/bin/env bash
# Separação de fontes com Demucs (modelo htdemucs: vocals / drums / bass / other).
# Uso: ./02_separar_stems.sh audio.wav [pasta_saida]
# Saída: <pasta_saida>/htdemucs/<nome>/{vocals,drums,bass,other,no_vocals}.wav
# O Demucs separa banda/pop/gospel; NÃO separa famílias orquestrais (ver docs/metodo).
set -e
IN="${1:?uso: $0 audio.wav [saida]}"; OUT="${2:-stems}"
python -m demucs -n htdemucs --device cpu -o "$OUT" "$IN"
# stem instrumental (tudo menos voz), usado pelos scripts de fidelidade em gloria/
python -m demucs -n htdemucs --device cpu --two-stems vocals -o "$OUT" "$IN"
