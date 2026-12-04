"""The watercolour film in Urdu: the same scene as ../watercolour (see ../strip.py) on an Urdu voiceover.

Two shims, so strip.py stays as it is:
  - doc.W(line, english_word): the scene asks for English cue words; CUE maps each one to the Urdu
    word that carries the same beat, and the time comes from its letter share of the Urdu line.
  - captions: burnt into each finished frame (after the film finish) by a Renderer.post wrapper,
    from make_captions.cues(), white Nastaliq on a soft dark band, as the English versions have.
  - draw_text / text_width: on-screen labels go through TR, and Urdu is set right to left in Noto
    Nastaliq Urdu by PIL + libraqm (skia's own text drawing does no Arabic-script shaping), cached as
    images and drawn where the Latin text would have been.
"""
import pathlib
import re
import sys

import numpy as np
import skia
from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import engine  # noqa: E402
import strip  # noqa: E402

CUE = {
    (1, "fourteen"): "چودہ", (1, "sultan"): "سلطان", (1, "twenty"): "اکیس",
    (2, "thousand"): "ہزار", (2, "walls"): "فصیلیں",
    (3, "hill"): "پہاڑی",
    (4, "Ottomans"): "عثمانیوں", (4, "capital"): "دارالحکومت", (4, "fell"): "فتح",
    (5, "continents"): "براعظموں", (5, "height"): "عروج", (5, "three"): "تین",
    (6, "Vienna"): "ویانا", (6, "centuries"): "صدیوں", (6, "decline"): "زوال", (6, "defeat"): "شکست", (6, "two"): "دو",
    (7, "last"): "آخری", (7, "nineteen"): "انیس",
    (8, "dragging"): "گھسیٹنے", (8, "ended"): "خاتمہ",
}

TR = {
    "Mehmed II, age 21": "محمد دوم، عمر 21 سال",
    "YEARS OLD": "سال پرانی فصیلیں",
    "NEW CAPITAL": "نیا دارالحکومت",
    "over the hill!": "پہاڑی کے اوپر سے!",
    "c. 1600": "تقریباً 1600",
    "the last sultan": "آخری سلطان",
    "Europe": "یورپ", "Asia": "ایشیا", "Africa": "افریقہ",
    "Vienna 1683": "ویانا 1683",
    "200 years": "200 سال",
    "THE OTTOMAN EMPIRE  1299-1922": "سلطنتِ عثمانیہ  1299–1922",
}

FONT = str(HERE / "fonts" / "NotoNastaliqUrdu.ttf")
EM = 0.78                 # Nastaliq em per Latin em: about the same visual height as the label it replaces
_fonts, _cache = {}, {}
ARABIC = re.compile(r"[؀-ۿ]")


def _font(px, bold):
    key = (px, bold)
    if key not in _fonts:
        f = ImageFont.truetype(FONT, px, layout_engine=ImageFont.Layout.RAQM)
        try:
            f.set_variation_by_name("Bold" if bold else "Regular")
        except Exception:
            pass
        _fonts[key] = f
    return _fonts[key]


def _label(text, px, bold):
    """(skia image, width px, baseline px) of the text set right to left at px, white on clear."""
    key = (text, px, bold)
    if key not in _cache:
        f = _font(px, bold)
        x0, y0, x1, y1 = f.getbbox(text, direction="rtl", anchor="ls")
        pad = px // 6
        im = Image.new("L", (x1 - x0 + 2 * pad, y1 - y0 + 2 * pad), 0)
        ImageDraw.Draw(im).text((pad - x0, pad - y0), text, font=f, fill=255, direction="rtl", anchor="ls")
        a = np.array(im)
        rgba = np.zeros(a.shape + (4,), np.uint8); rgba[..., :3] = 255; rgba[..., 3] = a
        img = skia.Image.fromarray(rgba, colorType=skia.ColorType.kRGBA_8888_ColorType, alphaType=skia.AlphaType.kUnpremul_AlphaType)
        _cache[key] = (img, x1 - x0, pad - y0, pad - x0, f.getbbox(text, direction="rtl", anchor="ls")[0])
    return _cache[key]


_latin_draw, _latin_width = engine.draw_text, engine.text_width


def _urdu_width(text, size):
    f = _font(100, False)
    x0, _, x1, _ = f.getbbox(text, direction="rtl", anchor="ls")
    return (x1 - x0) / 100 * size * EM


def draw_text(c, res, text, x, y, size, font="serif", rgb=engine.CREAM, a=1.0, track=0.0, align="left", reveal=None):
    src = text
    text = TR.get(text, text)
    if not ARABIC.search(text):
        return _latin_draw(c, res, text, x, y, size, font, rgb, a, track, align, reveal)
    em = size * EM
    scale = abs(c.getTotalMatrix().getScaleX()) or 1.0
    px = int(min(400, max(16, 2 ** round(np.log2(max(em * scale, 1)) * 4) / 4)))   # quarter-octave steps
    img, wpx, base, ox, _ = _label(text, px, font in ("cond", "serif"))
    k = em / px
    w = wpx * k
    x0 = x - w / 2 if align == "center" else x - w if align == "right" else x
    u = 1.0 if reveal is None else max(0.0, min(1.0, reveal / max(1, len(src))))
    if u <= 0:
        return w
    p = skia.Paint(AntiAlias=True)
    p.setColorFilter(skia.ColorFilters.Blend(skia.Color(*rgb), skia.BlendMode.kSrcIn))
    p.setAlphaf(max(0.0, min(1.0, a)))
    c.save()
    if u < 1:   # written right to left: reveal from the right edge
        c.clipRect(skia.Rect.MakeLTRB(x0 + w * (1 - u), y - em * 3, x0 + w + em, y + em * 2))
    dst = skia.Rect.MakeXYWH(x0 - ox * k, y - base * k, img.width() * k, img.height() * k)
    c.drawImageRect(img, dst, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), p)
    c.restore()
    return w


def text_width(res, text, size, font="serif", track=0.0):
    text = TR.get(text, text)
    if ARABIC.search(text):
        return _urdu_width(text, size)
    return _latin_width(res, text, size, font, track)


for mod in (engine, strip):
    mod.draw_text, mod.text_width = draw_text, text_width


def _urdu_W(doc):
    def W(i, word, nth=0):
        ur = CUE.get((i, word))
        if ur is None:
            raise KeyError(f"no Urdu cue for line {i} word {word!r}: add it to CUE in scene.py")
        vo = doc.seg[i]["vo"]
        idx = vo.find(ur)
        if idx < 0:
            raise KeyError(f"{ur!r} is not in line {i}: {vo}")
        letters = lambda s: len(re.sub(r"[\W\d_]", "", s))
        return doc.L(i) + (doc.E(i) - doc.L(i)) * letters(vo[:idx]) / max(1, letters(vo))
    return W


# ---------------------------------------------------------------- captions on the finished frame
from make_captions import cues as _cues  # noqa: E402

_cap_cache = {}


def _caption_layer(text, W, H):
    """RGBA band for the bottom of a W x H frame with the caption centred in it."""
    key = (text, W, H)
    if key not in _cap_cache:
        band_h = int(H * 0.26)
        px = int(H * 0.052)
        f = _font(px, False)
        x0, y0, x1, y1 = f.getbbox(text, direction="rtl", anchor="ms")
        band = np.zeros((band_h, W, 4), np.uint8)
        ramp_ = np.clip(np.linspace(-0.2, 1.0, band_h), 0, 1) ** 1.2 * 200
        band[..., 3] = ramp_[:, None].astype(np.uint8)
        im = Image.fromarray(band, "RGBA")
        d = ImageDraw.Draw(im)
        base = band_h - int(H * 0.085)
        sw = max(2, px // 18)
        d.text((W // 2 + 2, base + 4), text, font=f, fill=(0, 0, 0, 150), direction="rtl", anchor="ms", stroke_width=sw, stroke_fill=(0, 0, 0, 150))
        d.text((W // 2, base), text, font=f, fill=(255, 255, 255, 255), direction="rtl", anchor="ms", stroke_width=sw, stroke_fill=(28, 22, 26, 255))
        _cap_cache[key] = np.asarray(im).astype(np.float32) / 255.0
    return _cap_cache[key]


def _with_captions(img, t, cue_list):
    a = 0.0
    for t0, t1, text in cue_list:
        if t0 - 0.12 <= t < t1 + 0.12:
            a = min(1.0, (t - t0 + 0.12) / 0.12, (t1 + 0.12 - t) / 0.12)
            break
    if a <= 0:
        return img
    H, W = img.shape[:2]
    lay = _caption_layer(text, W, H)
    out = img.astype(np.float32)
    al = lay[..., 3:4] * a
    out[H - lay.shape[0]:] = out[H - lay.shape[0]:] * (1 - al) + lay[..., :3] * 255 * al
    return out.astype(np.uint8)


_prev_post = engine.Renderer.post


def _post(self, img, n):
    out = _prev_post(self, img, n)
    cl = getattr(self.film, "caption_cues", None)
    return _with_captions(out, n / self.film.fps, cl) if cl else out


engine.Renderer.post = _post


def build_film(doc):
    doc.W = _urdu_W(doc)
    film = strip.build(doc, "watercolour")
    film.caption_cues = _cues(pathlib.Path(doc.dir))
    return film
