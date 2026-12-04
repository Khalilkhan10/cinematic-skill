#!/usr/bin/env python3
"""Make one project folder per style, all sharing the stickman film's Kokoro voice and timing.

  python3 setup_styles.py whiteboard chalkboard ...     (no names: every style in strip.STYLES)

Each folder gets script.json, the audio, the c. 1600 empire outline, textures, its two fonts
and a three-line scene.py that calls strip.build(doc, "<style>").
"""
import json
import pathlib
import shutil
import subprocess
import sys

import numpy as np
from PIL import Image, ImageFilter

HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE.parent / "ottoman-stickman"
SCRIPTS = HERE.parent.parent / "skills" / "cinematic-film" / "scripts"
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(SCRIPTS))


def noise(seed, size=1024, scale=1.0):
    rng = np.random.default_rng(seed)
    n = np.zeros((size, size), np.float32)
    for k, amp in ((4, 0.5), (16, 0.3), (64, 0.15), (256, 0.05)):
        small = rng.standard_normal((k, k)).astype(np.float32)
        big = np.asarray(Image.fromarray(small).resize((size, size), Image.BICUBIC))
        n += big * amp
    n = n * scale
    return n


def texture(rgb, seed, var=8, speck=0.0, size=1024):
    n = noise(seed, size)
    img = np.clip(np.array(rgb, np.float32)[None, None, :] + n[..., None] * var, 0, 255)
    if speck:
        rng = np.random.default_rng(seed + 1)
        m = rng.random((size, size)) < speck
        img[m] = img[m] * 0.82
    return Image.fromarray(img.astype(np.uint8))


def make_textures(prep):
    prep.mkdir(parents=True, exist_ok=True)
    texture((246, 246, 244), 1, 2.5).save(prep / "whiteboard.png")
    ch = texture((38, 62, 50), 2, 7)
    ch = Image.blend(ch, ch.filter(ImageFilter.GaussianBlur(3)), 0.5)
    ch.save(prep / "chalkboard.png")
    texture((226, 218, 196), 3, 6, speck=0.004).save(prep / "newsprint.png")
    texture((240, 222, 192), 4, 5, speck=0.002).save(prep / "cardstock.png")
    texture((20, 28, 46), 5, 2).save(prep / "navy.png")
    texture((228, 208, 164), 6, 10, speck=0.002).save(prep / "parchment.png")
    texture((92, 148, 252), 7, 0.5).save(prep / "sky.png")


FONTS = {}


def main():
    import strip
    names = sys.argv[1:] or list(strip.STYLES)
    for name in names:
        st = strip.STYLES[name]
        d = HERE / name
        (d / "audio").mkdir(parents=True, exist_ok=True)
        for f in ("script.json", "photos.json", "map.json", "beats.md"):
            shutil.copy(SRC / f, d / f)
        for f in ("narration.m4a", "timing.json", "segments.json"):
            shutil.copy(SRC / "audio" / f, d / "audio" / f)
        prep = d / "assets" / "prep"; prep.mkdir(parents=True, exist_ok=True)
        shutil.copy(SRC / "assets" / "prep" / "map_o1600.json", prep / "map_o1600.json")
        if not (prep / "paper.png").exists():
            subprocess.run([sys.executable, str(SCRIPTS / "prep_assets.py"), "--project", str(d)], check=True, capture_output=True)
        make_textures(prep)
        (d / "fonts").mkdir(exist_ok=True)
        cond, hand = st["fonts"]
        shutil.copy(HERE / "fonts" / f"{cond}.ttf", d / "fonts" / "cond.ttf")
        shutil.copy(HERE / "fonts" / f"{hand}.ttf", d / "fonts" / "hand.ttf")
        (d / "scene.py").write_text(
            f'"""The 30 s Ottoman story in the {name} style: see ../strip.py."""\n'
            "import pathlib, sys\n"
            "sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))\n"
            "from strip import build\n\n\n"
            f"def build_film(doc):\n    return build(doc, {name!r})\n")
        print("ready", d)


if __name__ == "__main__":
    main()
