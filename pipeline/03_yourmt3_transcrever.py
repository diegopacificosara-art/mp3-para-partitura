"""YourMT3+ (YPTF.MoE+Multi noPS) em CPU, precisão 32. Uso: python 03_yourmt3_transcrever.py AUDIO.wav SAIDA_DIR"""
import os, sys, shutil, time
# pasta "space" do YourMT3 baixada por 03_yourmt3_setup.sh (por padrão, a pasta deste arquivo)
HERE = os.environ.get("YMT3_SPACE", os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(HERE, "amt/src"))
os.chdir(HERE)
import torch, torchaudio, soundfile as sf
def _load(uri, **k):   # torchaudio novo exige torchcodec; usar soundfile
    y, sr = sf.read(uri, always_2d=True, dtype="float32"); return torch.from_numpy(y.T.copy()), sr
torchaudio.load = _load
from model_helper import load_model_checkpoint, transcribe
audio, outdir = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
ck = "mc13_256_g4_all_v7_mt3f_sqr_rms_moe_wf4_n8k2_silu_rope_rp_b36_nops@last.ckpt"
args = [ck, '-p', '2024', '-tk', 'mc13_full_plus_256', '-dec', 'multi-t5', '-nl', '26', '-enc', 'perceiver-tf',
        '-sqr', '1', '-ff', 'moe', '-wf', '4', '-nmoe', '8', '-kmoe', '2', '-act', 'silu', '-epe', 'rope',
        '-rp', '1', '-ac', 'spec', '-hop', '300', '-atc', '1', '-pr', '32']
t0 = time.time(); model = load_model_checkpoint(args=args, device="cpu"); print("load %.1fs" % (time.time() - t0))
name = os.path.splitext(os.path.basename(audio))[0]
t0 = time.time(); mid = transcribe(model, {"filepath": audio, "track_name": name}); print("transcribe %.1fs" % (time.time() - t0))
os.makedirs(outdir, exist_ok=True); shutil.copy(mid, os.path.join(outdir, name + "_yourmt3.mid")); print("ok", outdir)
