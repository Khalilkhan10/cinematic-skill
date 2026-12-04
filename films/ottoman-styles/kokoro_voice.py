#!/usr/bin/env python3
"""Voice every script line with Kokoro (the Kokoro-82M model, via kokoro-onnx), one clip per line.

  pip install kokoro-onnx soundfile
  # model files: github.com/thewh1teagle/kokoro-onnx/releases (model-files-v1.0)
  python3 kokoro_voice.py --project . --models ~/kokoro --voice bm_george

A line with a "phonemes" field is read from those phonemes as given (for languages where the
phonemizer needs a hand: see watercolour-ur/script.json).

Writes audio/lines/segNN.wav and audio/segments.json directly, so split_takes.py is not needed:
run build_narration.py next.
"""
import argparse
import json
import pathlib

import soundfile as sf
from kokoro_onnx import Kokoro

ap = argparse.ArgumentParser()
ap.add_argument("--project", default=".")
ap.add_argument("--models", default=str(pathlib.Path.home() / "kokoro"))
ap.add_argument("--voice", default="bm_george")
ap.add_argument("--lang", default="en-gb")
ap.add_argument("--speed", type=float, default=1.0)
a = ap.parse_args()

proj, md = pathlib.Path(a.project), pathlib.Path(a.models)
k = Kokoro(str(md / "kokoro-v1.0.onnx"), str(md / "voices-v1.0.bin"))
script = json.loads((proj / "script.json").read_text())
out = proj / "audio" / "lines"; out.mkdir(parents=True, exist_ok=True)
segs = []
for take in script["takes"]:
    for n, l in enumerate(take["lines"]):
        last = n == len(take["lines"]) - 1
        if l.get("phonemes"):
            samples, sr = k.create(l["phonemes"], voice=a.voice, speed=a.speed, is_phonemes=True)
        else:
            samples, sr = k.create(l["spoken"], voice=a.voice, speed=a.speed, lang=a.lang)
        sf.write(out / f"seg{l['id']:02d}.wav", samples, sr)
        segs.append({"id": l["id"], "scene": take["take"], "caption": l["text"], "vo": l["spoken"],
                     "gap_after": l.get("gap_after", 1.0 if last else 0.45)})
        print(f"{l['id']:3d}  {len(samples) / sr:5.2f}s  {l['spoken']}")
(proj / "audio" / "segments.json").write_text(json.dumps({"segments": segs}, indent=1))
