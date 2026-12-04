#!/usr/bin/env python3
"""samples/*.wav -> out/urdu-voice-options.mp4 (a title card per voice, then its sample) and out/NN_name.mp3."""
import json, pathlib, subprocess
from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
F = HERE.parent / "fonts"
scores = json.loads((HERE / "scores.json").read_text())
L = {l["id"]: l for t in json.loads((HERE.parent / "watercolour-ur/script.json").read_text())["takes"] for l in t["lines"]}
DESC = {
    "01_hm_omega": ("Kokoro hm_omega", "male, Hindi voice (used in the Urdu film)"),
    "02_hm_psi": ("Kokoro hm_psi", "male, Hindi voice, lighter"),
    "03_hf_alpha": ("Kokoro hf_alpha", "female, Hindi voice"),
    "04_hf_beta": ("Kokoro hf_beta", "female, Hindi voice, softer"),
    "05_omega_psi": ("Blend: omega + psi", "male, between the two male voices"),
    "06_alpha_beta": ("Blend: alpha + beta", "female, between the two female voices"),
    "07_omega_george": ("Blend: omega + bm_george", "male, with the English film's British narrator"),
    "08_psi_michael": ("Blend: psi + am_michael", "deeper male, with an American narrator"),
    "09_beta_emma": ("Blend: beta + bf_emma", "female, with a British narrator"),
    "10_mms_urdu": ("Meta MMS-TTS Urdu", "native Urdu model (non-commercial licence)"),
}
out = HERE / "out"; out.mkdir(exist_ok=True)
bg = Image.open(HERE.parent / "watercolour/assets/prep/paper.png").convert("RGB").resize((1920, 1080))
big = ImageFont.truetype(str(F / "PlayfairDisplay.ttf"), 92)
mid = ImageFont.truetype(str(F / "PlayfairDisplay.ttf"), 46)
small = ImageFont.truetype(str(F / "PlayfairDisplay.ttf"), 34)
ur = ImageFont.truetype(str(F / "NotoNastaliqUrdu.ttf"), 50, layout_engine=ImageFont.Layout.RAQM)
ink, red = (52, 46, 52), (170, 60, 70)
parts = []
for i, (key, (title, desc)) in enumerate(DESC.items(), 1):
    im = bg.copy(); d = ImageDraw.Draw(im)
    d.text((960, 250), f"{i} / 10", font=mid, fill=red, anchor="ms")
    d.text((960, 380), title, font=big, fill=ink, anchor="ms")
    d.text((960, 460), desc, font=mid, fill=ink, anchor="ms")
    d.text((960, 540), f"Whisper understood {100 * (1 - scores[key]['cer']):.0f}% of the letters", font=small, fill=(120, 110, 110), anchor="ms")
    for j, n in enumerate((1, 3)):
        d.text((960, 700 + 120 * j), L[n]["text"], font=ur, fill=ink, anchor="ms", direction="rtl")
    card = out / f"card{i:02d}.png"; im.save(card)
    wav = HERE / "samples" / f"{key}.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-b:a", "160k", str(out / f"{key}.mp3")], check=True)
    seg = out / f"seg{i:02d}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", "30", "-i", str(card), "-i", str(wav),
                    "-af", "adelay=700|700,apad=pad_dur=0.8,aresample=48000", "-ac", "2", "-c:v", "libx264", "-tune", "stillimage",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", str(seg)], check=True)
    parts.append(seg)
(out / "list.txt").write_text("".join(f"file '{p.name}'\n" for p in parts))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(out / "list.txt"), "-c", "copy",
                "-movflags", "+faststart", str(out / "urdu-voice-options.mp4")], check=True)
for p in parts + [out / "list.txt"] + sorted(out.glob("card*.png"))[1:]:
    p.unlink()
print("ok")
