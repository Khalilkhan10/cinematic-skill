#!/usr/bin/env python3
"""Option 10: Meta's MMS-TTS model trained on Urdu itself (facebook/mms-tts-urd-script_arabic, a VITS
model, CC BY-NC 4.0: non-commercial use only). Reads lines 1 and 3 from the Urdu script text.
Writes samples/10_mms_urdu.wav."""
import json, pathlib
import numpy as np, soundfile as sf, torch
from transformers import AutoTokenizer, VitsModel

HERE = pathlib.Path(__file__).resolve().parent
lines = {l["id"]: l for t in json.loads((HERE.parent / "watercolour-ur/script.json").read_text())["takes"] for l in t["lines"]}
name = "facebook/mms-tts-urd-script_arabic"
tok, model = AutoTokenizer.from_pretrained(name), VitsModel.from_pretrained(name)
torch.manual_seed(7)
sr = model.config.sampling_rate
parts = []
for i in (1, 3):
    with torch.no_grad():
        w = model(**tok(lines[i]["spoken"], return_tensors="pt")).waveform[0].numpy()
    parts += [w, np.zeros(int(sr * 0.45), np.float32)]
sf.write(HERE / "samples" / "10_mms_urdu.wav", np.concatenate(parts[:-1]), sr)
print("10_mms_urdu", sr)
