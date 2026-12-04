#!/usr/bin/env python3
"""Urdu captions from audio/timing.json. cues() is used by scene.py, which draws them into the frames
(PIL + libraqm set the Nastaliq right to left; this machine's libass drew empty boxes for Urdu).
Run as a script to write out/captions.srt for players. Lines longer than 55 characters split at the
comma, timed by the letter share of the spoken text."""
import json
import pathlib
import re

PROJ = pathlib.Path(__file__).resolve().parent


def cues(proj=PROJ):
    out = []
    for s in json.loads((proj / "audio" / "timing.json").read_text())["segments"]:
        text, t0, t1 = s["caption"], s["start"], s["end"]
        split = lambda x: [p.strip() for p in re.split(r"(?<=،)\s+", x)]
        parts, spoken = ([text], [s["vo"]]) if len(text) <= 55 else (split(text), split(s["vo"]))
        n = [len(re.sub(r"\W", "", p)) for p in (spoken if len(spoken) == len(parts) else parts)]
        t = t0
        for p, k in zip(parts, n):
            d = (t1 - t0) * k / sum(n)
            out.append((t, t + d, p)); t += d
    return out


if __name__ == "__main__":
    def ts(t):
        return f"{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{t % 60:06.3f}".replace(".", ",")
    c = cues()
    (PROJ / "out").mkdir(exist_ok=True)
    (PROJ / "out" / "captions.srt").write_text("\n".join(f"{i}\n{ts(a)} --> {ts(b)}\n{t}\n" for i, (a, b, t) in enumerate(c, 1)), encoding="utf-8")
    print(len(c), "captions -> out/captions.srt")
