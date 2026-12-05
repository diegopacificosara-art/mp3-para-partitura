#!/usr/bin/env bash
# Instala o YourMT3+ (transcrição multi-instrumento) FORA deste repositório.
# O YourMT3 NÃO está incluído aqui: o script baixa o código e o checkpoint do Space oficial no Hugging Face
#   https://huggingface.co/spaces/mimbres/YourMT3   (código-fonte: https://github.com/mimbres/YourMT3)
# Veja NOTICE.md sobre as licenças do upstream.
set -e
YMT3_HOME="${YMT3_HOME:-$HOME/yourmt3}"
python3 -m venv "$YMT3_HOME/venv"
. "$YMT3_HOME/venv/bin/activate"
pip install -q --upgrade pip
pip install -q torch torchaudio --index-url https://download.pytorch.org/whl/cpu
pip install -q "lightning>=2.2.1" "transformers==4.45.1" "numpy==1.26.4" einops librosa mido deprecated mir_eval huggingface_hub soundfile
YMT3_HOME="$YMT3_HOME" python - <<'PY'
import os
from huggingface_hub import snapshot_download
home = os.environ["YMT3_HOME"]
p = snapshot_download(repo_id="mimbres/YourMT3", repo_type="space", local_dir=os.path.join(home, "space"),
    allow_patterns=["*.py", "amt/src/**", "amt/logs/2024/mc13_256_g4_all_v7_mt3f_sqr_rms_moe_wf4_n8k2_silu_rope_rp_b36_nops/checkpoints/last.ckpt"])
print("baixado em", p)
PY
# Copie 03_yourmt3_transcrever.py para $YMT3_HOME/space/ (ou aponte YMT3_SPACE para essa pasta).
echo SETUP_DONE
