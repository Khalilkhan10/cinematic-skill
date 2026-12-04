#!/usr/bin/env python3
"""Nine Kokoro voice options for Urdu: the four Hindi voices and five blends of their style vectors with
each other and with English narrators. Each reads lines 1 and 3 of ../watercolour-ur/script.json from
its hand-checked phonemes. Writes samples/NN_name.wav."""
import json, os, pathlib
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

HERE = pathlib.Path(__file__).resolve().parent
MD = pathlib.Path(os.environ.get("KOKORO_MODELS", "/home/user/kokoro"))
k = Kokoro(str(MD / "kokoro-v1.0.onnx"), str(MD / "voices-v1.0.bin"))
lines = {l["id"]: l for t in json.loads((HERE.parent / "watercolour-ur/script.json").read_text())["takes"] for l in t["lines"]}
V = lambda n: k.get_voice_style(n)
VOICES = [
    ("01_hm_omega", "male, Hindi voice (the one in the film)", V("hm_omega")),
    ("02_hm_psi", "male, Hindi voice, lighter", V("hm_psi")),
    ("03_hf_alpha", "female, Hindi voice", V("hf_alpha")),
    ("04_hf_beta", "female, Hindi voice, softer", V("hf_beta")),
    ("05_omega_psi", "male blend: omega + psi", (V("hm_omega") + V("hm_psi")) / 2),
    ("06_alpha_beta", "female blend: alpha + beta", (V("hf_alpha") + V("hf_beta")) / 2),
    ("07_omega_george", "male blend: omega + British narrator (bm_george)", 0.65 * V("hm_omega") + 0.35 * V("bm_george")),
    ("08_psi_michael", "deep male blend: psi + American narrator (am_michael)", 0.65 * V("hm_psi") + 0.35 * V("am_michael")),
    ("09_beta_emma", "female blend: beta + British narrator (bf_emma)", 0.65 * V("hf_beta") + 0.35 * V("bf_emma")),
]
out = HERE / "samples"; out.mkdir(exist_ok=True)
gap = np.zeros(int(24000 * 0.45), np.float32)
for name, desc, style in VOICES:
    parts = []
    for i in (1, 3):
        a, sr = k.create(lines[i]["phonemes"], voice=style, speed=1.1, is_phonemes=True)
        parts += [a, gap]
    sf.write(out / f"{name}.wav", np.concatenate(parts[:-1]), sr)
    print(name, desc)
