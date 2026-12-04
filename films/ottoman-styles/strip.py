"""The 30 second Ottoman story (same Kokoro voice, same eight lines) drawn in many styles.

Each style project's scene.py calls build(doc, "<style>"). The layout is one long strip, left to
right: the sultan walks to the walls, men push a ship over a hill, the walls fall and the flag goes
up, the empire's outline (c. 1600) appears, a chart falls from the 1683 peak, the last sultan sails
away, and the camera pulls back over everything.

What changes per style is how things are drawn: line quality (ink, marker, chalk, blueprint, none),
fills (flat, wash, hatch, shadowed cut paper), figures (stick, silhouette, cut-out, robed miniature),
palette, board, type, and an optional whole-frame finish (pixel art, newspaper halftone).
"""
import math
import random

import numpy as np
import skia
from PIL import Image

import engine
from engine import (BigText, Counter, Film, Item, PenMark, clamp, draw_text, ease_in_out, ease_out_back,
                    ease_out_cubic, partial_path, ramp)

LW = 22

# ---------------------------------------------------------------- styles
BASE_PAL = dict(ink=(34, 30, 28), accent=(178, 38, 30), sea=(150, 190, 206), sea_line=(60, 110, 140), sand=(218, 200, 156),
                stone=(226, 218, 200), head=(250, 248, 242), wood=(150, 104, 66), sail=(178, 38, 30), text=(34, 30, 28),
                hand=(178, 38, 30), hilite=(246, 206, 46), hilite_text=(34, 30, 28), skin=(232, 196, 160),
                robe1=(178, 38, 30), robe2=(40, 90, 150), robe3=(52, 120, 70), gold=(196, 152, 48), map=(178, 38, 30), turban=(250, 248, 242))

STYLES = {
    "whiteboard": dict(
        look=dict(board="whiteboard.png", bg=(246, 246, 244), grade=(1.0, 1.0, 1.0), grain=0.006, glow=0.0, vignette=0.12, curve=0.05, dim=(120, 120, 120)),
        pal=dict(ink=(26, 28, 34), accent=(196, 32, 36), sea=(70, 120, 200), sea_line=(40, 80, 170), sand=(240, 200, 90), stone=(250, 250, 250),
                 head=(255, 255, 255), wood=(120, 80, 50), text=(26, 28, 34), hand=(30, 70, 170), map=(196, 32, 36)),
        line="marker", fill="marker", figure="stick", drawon=True, boil=0, amp=1.0, lw=1.0, grunge=False,
        fonts=("PermanentMarker", "PatrickHand")),
    "chalkboard": dict(
        look=dict(board="chalkboard.png", bg=(34, 58, 46), grade=(1.0, 1.0, 1.0), grain=0.03, glow=0.06, vignette=0.55, curve=0.1, dim=(10, 20, 15)),
        pal=dict(ink=(236, 238, 230), accent=(250, 214, 96), sea=(120, 170, 210), sea_line=(150, 200, 235), sand=(230, 200, 140), stone=(236, 238, 230),
                 head=(60, 84, 70), wood=(220, 170, 120), sail=(240, 120, 110), text=(240, 242, 236), hand=(250, 214, 96), hilite=(250, 214, 96),
                 map=(240, 120, 110), turban=(240, 242, 236)),
        line="chalk", fill="chalk", figure="stick", drawon=True, boil=6, amp=1.2, lw=1.1, grunge=True,
        fonts=("BebasNeue", "PatrickHand")),
    "blueprint": dict(
        look=dict(board="blueprint.png", bg=(12, 30, 60), grade=(0.98, 1.0, 1.04), grain=0.015, glow=0.22, vignette=0.55, curve=0.15, dim=(4, 10, 24)),
        pal=dict(ink=(226, 238, 252), accent=(255, 214, 120), sea=(120, 170, 230), sea_line=(170, 210, 250), sand=(226, 238, 252), stone=(226, 238, 252),
                 head=(20, 48, 90), wood=(226, 238, 252), sail=(255, 214, 120), text=(236, 244, 255), hand=(255, 214, 120), hilite=(255, 214, 120),
                 map=(255, 214, 120), turban=(226, 238, 252)),
        line="blueprint", fill="hatch", figure="stick", drawon=True, boil=0, amp=0.0, lw=0.55, grunge=False, callouts=True,
        fonts=("Oswald", "SpecialElite")),
    "newspaper": dict(
        look=dict(board="newsprint.png", bg=(222, 214, 192), grade=(1.0, 1.0, 1.0), grain=0.0, glow=0.0, vignette=0.0, curve=0.15, dim=(90, 80, 60)),
        pal=dict(ink=(28, 24, 20), accent=(28, 24, 20), sea=(150, 150, 150), sea_line=(60, 60, 60), sand=(170, 170, 170), stone=(200, 200, 200),
                 head=(236, 232, 220), wood=(90, 90, 90), sail=(70, 70, 70), text=(28, 24, 20), hand=(60, 50, 40), hilite=(28, 24, 20),
                 hilite_text=(236, 228, 210), map=(150, 150, 150)),
        line="ink", fill="flat", figure="stick", drawon=False, boil=4, amp=0.7, lw=1.0, grunge=True, post="halftone", headlines=True,
        fonts=("OldStandard", "SpecialElite")),
    "papercut": dict(
        look=dict(board="cardstock.png", bg=(240, 224, 196), grade=(1.02, 1.0, 0.97), grain=0.012, glow=0.04, vignette=0.35, curve=0.12, dim=(120, 100, 80)),
        pal=dict(ink=(70, 46, 40), accent=(200, 50, 40), sea=(64, 140, 180), sea_line=(40, 100, 140), sand=(230, 176, 90), stone=(242, 232, 210),
                 head=(240, 200, 160), wood=(150, 90, 50), sail=(206, 56, 44), text=(70, 40, 34), hand=(200, 50, 40), hilite=(250, 196, 60),
                 skin=(236, 190, 150), robe1=(204, 54, 44), robe2=(60, 110, 170), map=(206, 56, 44)),
        line="none", fill="paper", figure="cutout", drawon=False, boil=4, amp=0.0, lw=1.0, grunge=False, shadow=True, jitter=True,
        fonts=("Oswald", "Caveat")),
    "flat": dict(
        look=dict(board="navy.png", bg=(18, 26, 44), grade=(1.0, 1.0, 1.0), grain=0.004, glow=0.05, vignette=0.2, curve=0.05, dim=(6, 10, 20)),
        pal=dict(ink=(230, 236, 245), accent=(255, 92, 92), sea=(46, 140, 220), sea_line=(110, 190, 250), sand=(255, 196, 70), stone=(200, 210, 228),
                 head=(255, 214, 170), wood=(160, 104, 70), sail=(255, 92, 92), text=(240, 244, 250), hand=(255, 196, 70), hilite=(255, 196, 70),
                 skin=(255, 206, 160), robe1=(255, 92, 92), robe2=(70, 200, 170), map=(255, 92, 92)),
        line="none", fill="flat", figure="cutout", drawon=False, boil=0, amp=0.0, lw=1.0, grunge=False, shadow=False,
        fonts=("Oswald", "Oswald")),
    "miniature": dict(
        look=dict(board="parchment.png", bg=(226, 206, 160), grade=(1.03, 1.0, 0.94), grain=0.02, glow=0.05, vignette=0.45, curve=0.12, dim=(90, 70, 40)),
        pal=dict(ink=(70, 40, 24), accent=(176, 34, 30), sea=(52, 112, 150), sea_line=(30, 70, 110), sand=(196, 164, 96), stone=(232, 214, 176),
                 head=(240, 210, 176), wood=(120, 70, 40), sail=(176, 34, 30), text=(80, 40, 20), hand=(150, 30, 26), hilite=(196, 152, 48),
                 skin=(234, 200, 160), robe1=(176, 34, 30), robe2=(36, 90, 140), robe3=(52, 112, 60), map=(176, 34, 30)),
        line="ink", fill="flat", figure="robed", drawon=False, boil=0, amp=0.5, lw=0.6, grunge=False, panels=True,
        fonts=("Cinzel", "PlayfairDisplay")),
    "watercolour": dict(
        look=dict(board="paper.png", bg=(240, 236, 228), grade=(1.02, 1.0, 0.98), grain=0.016, glow=0.06, vignette=0.3, curve=0.1, dim=(120, 110, 100)),
        pal=dict(ink=(52, 46, 52), accent=(190, 60, 60), sea=(90, 150, 200), sea_line=(60, 110, 160), sand=(226, 186, 120), stone=(214, 200, 180),
                 head=(248, 236, 222), wood=(160, 104, 70), sail=(200, 70, 60), text=(52, 46, 52), hand=(170, 60, 70), hilite=(240, 200, 110),
                 map=(200, 80, 70)),
        line="ink", fill="wash", figure="stick", drawon=False, boil=6, amp=0.6, lw=0.6, grunge=False,
        fonts=("PlayfairDisplay", "Caveat")),
    "pixel": dict(
        look=dict(board="sky.png", bg=(92, 148, 252), grade=(1.0, 1.0, 1.0), grain=0.0, glow=0.0, vignette=0.0, curve=0.0, dim=(20, 20, 60)),
        pal=dict(ink=(24, 20, 40), accent=(228, 40, 52), sea=(32, 96, 220), sea_line=(140, 200, 255), sand=(80, 184, 72), stone=(196, 180, 160),
                 head=(252, 216, 168), wood=(140, 76, 36), sail=(228, 40, 52), text=(255, 255, 255), hand=(255, 236, 80), hilite=(255, 236, 80),
                 skin=(252, 200, 150), robe1=(228, 40, 52), robe2=(40, 80, 200), map=(228, 40, 52)),
        line="clean", fill="flat", figure="cutout", drawon=False, boil=0, amp=0.0, lw=1.6, grunge=False, post="pixel", text_scale=0.55,
        fonts=("PressStart2P", "PressStart2P")),
    "silhouette": dict(
        look=dict(board="navy.png", bg=(40, 20, 40), grade=(1.03, 1.0, 0.98), grain=0.02, glow=0.3, vignette=0.55, curve=0.2, dim=(10, 4, 10)),
        pal=dict(ink=(16, 10, 18), accent=(255, 170, 80), sea=(40, 24, 50), sea_line=(255, 150, 90), sand=(16, 10, 18), stone=(16, 10, 18),
                 head=(16, 10, 18), wood=(16, 10, 18), sail=(16, 10, 18), text=(255, 236, 210), hand=(255, 190, 120), hilite=(255, 170, 80),
                 hilite_text=(30, 14, 20), map=(16, 10, 18), turban=(16, 10, 18)),
        line="ink", fill="flat", figure="silhouette", drawon=False, boil=0, amp=0.0, lw=1.0, grunge=False, sky=True,
        fonts=("BebasNeue", "Caveat")),
}

S = {}
P = {}


def use(name):
    S.clear(); S.update(STYLES[name]); S["name"] = name
    P.clear(); P.update(BASE_PAL); P.update(S["pal"])


def boil(t):
    return int(t * S["boil"]) if S.get("boil") else 0


def jit(seed, k, amp):
    r = random.Random(seed * 7919 + k * 104729)
    return r.uniform(-amp, amp), r.uniform(-amp, amp)


def paint(rgb, a=1.0, stroke=None, blur=None):
    return engine.paint(rgb, a, stroke, blur)


def wpath(pts, seed, amp=6.0, step=140, closed=False):
    amp = amp * S.get("amp", 1.0)
    if amp <= 0:
        p = skia.Path(); p.moveTo(*pts[0])
        for q in pts[1:]:
            p.lineTo(*q)
        if closed:
            p.close()
        return p
    dense = []
    n = len(pts) if closed else len(pts) - 1
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % len(pts)]
        m = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
        for k in range(m):
            u = k / m
            dense.append((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u))
    if not closed:
        dense.append(pts[-1])
    dense = [(x + jit(seed, i, amp)[0], y + jit(seed, i, amp)[1]) for i, (x, y) in enumerate(dense)]
    p = skia.Path(); p.moveTo(*dense[0])
    for i in range(1, len(dense) - 1):
        mx, my = (dense[i][0] + dense[i + 1][0]) / 2, (dense[i][1] + dense[i + 1][1]) / 2
        p.quadTo(dense[i][0], dense[i][1], mx, my)
    p.lineTo(*dense[-1])
    if closed:
        p.close()
    return p


def stroke(c, path, width, role="ink", a=1.0, u=1.0, seed=0):
    """Stroke a path in the style's line quality; u < 1 draws only the first part (draw-on)."""
    mode = S["line"]
    if mode == "none" or a <= 0 or u <= 0:
        return
    if u < 1:
        path = partial_path(path, u)
    rgb = P[role]
    w = width * S.get("lw", 1.0)
    if mode == "chalk":
        for k in range(3):
            p = paint(rgb, a * (0.5 if k == 0 else 0.28), stroke=w * (1.0 if k == 0 else 0.6))
            p.setPathEffect(skia.DiscretePathEffect.Make(22, 6 + k * 3, seed + k))
            c.save(); c.translate(k * 4 - 4, (k % 2) * 5)
            c.drawPath(path, p)
            c.restore()
    elif mode == "blueprint":
        c.drawPath(path, paint(rgb, a * 0.25, stroke=w * 3.0, blur=8))
        c.drawPath(path, paint(rgb, a, stroke=w))
    elif mode == "marker":
        c.drawPath(path, paint(rgb, a * 0.92, stroke=w * 1.1))
    else:
        c.drawPath(path, paint(rgb, a, stroke=w))


def fill(c, path, role, a=1.0, seed=0):
    mode = S["fill"]
    rgb = P[role]
    if a <= 0:
        return
    if mode == "hatch":
        c.drawPath(path, paint(rgb, 0.08 * a))
        return
    if mode == "chalk":
        p = paint(rgb, 0.22 * a)
        c.drawPath(path, p)
        return
    if mode == "marker":
        c.drawPath(path, paint(rgb, 0.35 * a))
        return
    if mode == "wash":
        r = random.Random(seed)
        for k in range(2):
            c.save(); c.translate(r.uniform(-30, 30), r.uniform(-30, 30))
            c.drawPath(path, paint(rgb, 0.32 * a, blur=10 + 14 * k))
            c.restore()
        c.drawPath(path, paint(rgb, 0.18 * a))
        return
    if mode == "paper" and S.get("shadow"):
        c.save(); c.translate(26, 34)
        c.drawPath(path, paint((40, 26, 16), 0.32 * a, blur=14))
        c.restore()
    c.drawPath(path, paint(rgb, a))


def line(c, pts, width, seed, role="ink", a=1.0, amp=6.0, closed=False, u=1.0):
    stroke(c, wpath(pts, seed, amp, closed=closed), width, role, a, u, seed)


def shape(c, pts, seed, fill_role, line_role="ink", a=1.0, amp=6.0, u=1.0, fa=1.0, width=LW):
    p = wpath(pts, seed, amp, closed=True)
    if fa > 0:
        fill(c, p, fill_role, a * fa, seed)
    stroke(c, p, width, line_role, a, u, seed)
    return p


def circle(c, x, y, r, seed, fill_role=None, line_role="ink", a=1.0, width=LW):
    pts = [(x + r * math.cos(2 * math.pi * i / 14), y + r * math.sin(2 * math.pi * i / 14)) for i in range(14)]
    p = wpath(pts, seed, r * 0.04 / max(S.get("amp", 1.0), 0.01) if S.get("amp", 1.0) > 0 else 0, step=1e9, closed=True)
    if S["fill"] != "none" and fill_role:
        if S["line"] == "none" and S.get("shadow"):
            fill(c, p, fill_role, a, seed)
        else:
            c.drawPath(p, paint(P[fill_role], a))
    stroke(c, p, width, line_role, a, 1.0, seed)


def drawon(t, t_in, dur=0.9):
    """How much of an item is drawn at t: a draw-on for whiteboard-like styles, else all of it once in."""
    if S.get("drawon"):
        return ease_in_out(ramp(t, t_in, dur))
    return 1.0 if t >= t_in else 0.0


# ---------------------------------------------------------------- figures
def pose_walk(t, speed=2.2, lean=4):
    s = math.sin(t * speed * 2 * math.pi)
    return dict(legs=(26 * s, -26 * s), arms=(18 - 28 * s, 18 + 28 * s), lean=lean, bob=abs(math.cos(t * speed * 2 * math.pi)) * 18)


def pose_stand(t):
    b = math.sin(t * 2.0) * 2
    return dict(legs=(7, -7), arms=(12 + b, 10 - b), lean=1, bob=0)


def pose_push(t):
    ph = t * 1.6 * 2 * math.pi
    s = math.sin(ph)
    return dict(legs=(30 + 14 * s, -18 + 14 * s), arms=(84, 92), lean=34, bob=abs(math.cos(ph)) * 10)


def pose_cheer(t):
    w = math.sin(t * 9) * 12
    return dict(legs=(10, -10), arms=(160 + w, 150 - w), lean=0, bob=abs(math.sin(t * 5)) * 60)


def pose_slump(t):
    return dict(legs=(5, -5), arms=(4, 2), lean=26, bob=-30, head_down=True)


def pose_wave(t):
    return dict(legs=(6, -6), arms=(150 + 22 * math.sin(t * 8), 14), lean=0, bob=0)


def pose_bump(t):
    return dict(legs=(-14, 12), arms=(60, 40), lean=-18, bob=0)


def skeleton(x, y, s, p, face):
    r = math.radians
    hip = (x, y - 430 * s - p.get("bob", 0) * s)
    feet = [(hip[0] + face * 440 * s * math.sin(r(g)), min(hip[1] + 440 * s * math.cos(r(g)), y)) for g in p["legs"]]
    ln = r(p["lean"])
    neck = (hip[0] + face * 340 * s * math.sin(ln), hip[1] - 340 * s * math.cos(ln))
    sh = (hip[0] + 0.82 * (neck[0] - hip[0]), hip[1] + 0.82 * (neck[1] - hip[1]))
    hands = [(sh[0] + face * 330 * s * math.sin(r(b)), sh[1] + 330 * s * math.cos(r(b))) for b in p["arms"]]
    hl = ln + (0.5 if p.get("head_down") else 0)
    head = (neck[0] + face * 135 * s * math.sin(hl), neck[1] - 135 * s * math.cos(hl))
    return hip, feet, neck, sh, hands, head


def draw_turban(c, head, s, face, seed, a, plume=False):
    tx, ty = head[0], head[1] - 105 * s
    oval = skia.Rect.MakeLTRB(tx - 140 * s, ty - 120 * s, tx + 140 * s, ty + 60 * s)
    if S["figure"] == "silhouette":
        c.drawOval(oval, paint(P["ink"], a)); return
    if S["line"] == "none" and S.get("shadow"):
        c.drawOval(oval.makeOffset(16 * s, 22 * s), paint((40, 26, 16), 0.3 * a, blur=8))
    c.drawOval(oval, paint(P["turban"], a))
    p = skia.Path(); p.addOval(oval)
    stroke(c, p, LW * 0.8 * s, "ink", a, 1, seed)
    c.drawCircle(tx + face * 30 * s, ty - 20 * s, 30 * s, paint(P["accent"] if S["name"] != "chalkboard" else P["sail"], a))
    if plume:
        line(c, [(tx + face * 30 * s, ty - 40 * s), (tx + face * 60 * s, ty - 200 * s)], 18 * s, seed + 2, "gold" if "gold" in P else "accent", a, amp=2)


def draw_figure(c, x, y, s, p, seed, face=1, turban=False, a=1.0, robe="robe2"):
    hip, feet, neck, sh, hands, head = skeleton(x, y, s, p, face)
    fig = S["figure"]
    if S.get("jitter"):
        jr = jit(seed // 100 * 100 + boil(0), 1, 1.5)[0]
        c.save(); c.rotate(jr, x, y)
    if fig == "stick":
        w = LW * s
        for i, f in enumerate(feet):
            line(c, [hip, f], w, seed + i, "ink", a, amp=4 * s)
        line(c, [hip, neck], w, seed + 3, "ink", a, amp=4 * s)
        for i, h in enumerate(hands):
            line(c, [sh, h], w, seed + 5 + i, "ink", a, amp=4 * s)
        circle(c, *head, 118 * s, seed + 9, "head", "ink", a, width=w)
        c.drawCircle(head[0] + face * 50 * s, head[1] - 14 * s, 13 * s, paint(P["ink"], a))
    elif fig == "silhouette":
        w = LW * s * 2.6
        for f in feet:
            c.drawLine(*hip, *f, paint(P["ink"], a, stroke=w))
        c.drawLine(*hip, *neck, paint(P["ink"], a, stroke=w * 1.5))
        for h in hands:
            c.drawLine(*sh, *h, paint(P["ink"], a, stroke=w * 0.9))
        c.drawCircle(*head, 125 * s, paint(P["ink"], a))
    elif fig in ("cutout", "robed"):
        body = P["robe1"] if turban else P[robe]
        dark = tuple(int(v * 0.7) for v in body)
        sh_on = S.get("shadow")
        passes = [(True, (26 * s, 34 * s)), (False, (0, 0))] if sh_on else [(False, (0, 0))]
        for shadow, (ox, oy) in passes:
            def P_(rgb, st=None):
                if shadow:
                    return paint((40, 26, 16), 0.3 * a, stroke=st, blur=10)
                return paint(rgb, a, stroke=st)
            c.save(); c.translate(ox, oy)
            if fig == "robed":
                for f in feet:
                    c.drawCircle(f[0], f[1] - 20 * s, 34 * s, P_(P["ink"]))
                robe_p = skia.Path()
                sway = 30 * s * math.sin(p["legs"][0] / 26)
                robe_p.moveTo(sh[0] - 90 * s, sh[1])
                robe_p.lineTo(sh[0] + 90 * s, sh[1])
                robe_p.lineTo(hip[0] + 230 * s + sway, y - 40 * s)
                robe_p.lineTo(hip[0] - 230 * s + sway, y - 40 * s)
                robe_p.close()
                c.drawPath(robe_p, P_(body))
                if not shadow:
                    c.drawPath(robe_p, paint(P["ink"], a, stroke=8 * s))
                    c.drawLine(hip[0] - 220 * s + sway, y - 70 * s, hip[0] + 220 * s + sway, y - 70 * s, paint(P["gold"], a, stroke=26 * s))
                    c.drawLine(neck[0], neck[1] + 20 * s, hip[0] + sway * 0.5, y - 80 * s, paint(P["gold"], a, stroke=14 * s))
                for h in hands:
                    c.drawLine(*sh, *h, P_(dark, 46 * s))
                    c.drawCircle(*h, 30 * s, P_(P["skin"]))
            else:
                for f in feet:
                    c.drawLine(*hip, *f, P_(dark, 64 * s))
                c.drawLine(*hip, *neck, P_(body, 150 * s))
                for h in hands:
                    c.drawLine(*sh, *h, P_(body, 56 * s))
                    c.drawCircle(*h, 36 * s, P_(P["skin"]))
            c.drawCircle(*head, 118 * s, P_(P["skin"]))
            if not shadow:
                if fig == "robed":
                    c.drawCircle(*head, 118 * s, paint(P["ink"], a, stroke=8 * s))
                c.drawCircle(head[0] + face * 50 * s, head[1] - 14 * s, 15 * s, paint(P["ink"], a))
            c.restore()
    if turban:
        draw_turban(c, head, s, face, seed + 11, a, plume=(fig == "robed"))
    if S.get("jitter"):
        c.restore()


class Figure(Item):
    z = 30

    def __init__(self, x, y, s, pose, t_in=0.0, t_out=None, face=1, turban=False, seed=1, robe="robe2"):
        super().__init__(t_in, t_out)
        self.x = x if callable(x) else (lambda t, v=x: v)
        self.y = y if callable(y) else (lambda t, v=y: v)
        self.face = face if callable(face) else (lambda t, v=face: v)
        self.s, self.pose, self.turban, self.seed, self.robe = s, pose, turban, seed, robe

    def draw(self, c, res, t):
        a = self.fade(t)
        k = ease_out_back(ramp(t, self.t_in, 0.35))
        if a <= 0 or k <= 0:
            return
        draw_figure(c, self.x(t), self.y(t), self.s * k, self.pose(t), self.seed * 100 + boil(t), self.face(t), self.turban, a, self.robe)


# ---------------------------------------------------------------- scenery
class Sky(Item):
    """Silhouette style: a sunset sky and a low sun behind the whole strip."""
    z = -5

    def __init__(self, x0, x1, y0, y1, suns=()):
        super().__init__(-1)
        self.r = skia.Rect.MakeLTRB(x0, y0, x1, y1)
        self.suns = suns

    def draw(self, c, res, t):
        f = (0 - self.r.top()) / (self.r.bottom() - self.r.top())        # the horizon sits at y = 0
        sh = skia.GradientShader.MakeLinear([(0, self.r.top()), (0, self.r.bottom())],
                                            [skia.Color(24, 12, 40), skia.Color(70, 30, 80), skia.Color(214, 92, 70), skia.Color(255, 186, 96),
                                             skia.Color(40, 20, 40), skia.Color(16, 8, 20)],
                                            [0.0, f * 0.55, f * 0.82, f * 0.997, f, 1.0])
        p = skia.Paint(); p.setShader(sh)
        c.drawRect(self.r, p)
        for sx, sy, sr in self.suns:
            c.drawCircle(sx, sy, sr * 1.8, paint((255, 210, 140), 0.25, blur=sr * 0.5))
            c.drawCircle(sx, sy, sr, paint((255, 226, 170), 0.95))


class Ground(Item):
    z = 2

    def __init__(self, x0, x1, y=0, seed=1, t_in=-1):
        super().__init__(t_in)
        self.x0, self.x1, self.y, self.seed = x0, x1, y, seed

    def bounds(self, res):
        return skia.Rect.MakeLTRB(self.x0 - 100, self.y - 100, self.x1 + 100, self.y + 2000)

    def draw(self, c, res, t):
        u = drawon(t, self.t_in)
        if S["line"] == "none" or S["figure"] == "silhouette" or S.get("post") == "pixel":
            role = "sand" if S["name"] in ("papercut", "pixel") else "stone" if S["name"] == "flat" else "ink"
            r = skia.Rect.MakeLTRB(self.x0, self.y, self.x0 + (self.x1 - self.x0) * u, self.y + (1800 if S["figure"] == "silhouette" else 700))
            p = skia.Path(); p.addRect(r)
            fill(c, p, role, 1.0 if S["name"] != "flat" else 0.25, self.seed)
            if S.get("post") == "pixel":
                c.drawRect(skia.Rect.MakeLTRB(r.left(), self.y, r.right(), self.y + 90), paint((60, 150, 52)))
        line(c, [(self.x0, self.y), (self.x1, self.y)], LW, self.seed * 50 + boil(t), amp=5, u=u)


class Sea(Item):
    z = 3

    def __init__(self, x0, x1, y=0, seed=2, t_in=-1):
        super().__init__(t_in)
        self.x0, self.x1, self.y, self.seed = x0, x1, y, seed

    def bounds(self, res):
        return skia.Rect.MakeLTRB(self.x0 - 100, self.y - 200, self.x1 + 100, self.y + 1900)

    def draw(self, c, res, t):
        u = drawon(t, self.t_in)
        if u <= 0:
            return
        deep = 1800 if S["figure"] == "silhouette" else 700
        p = skia.Path(); p.addRect(skia.Rect.MakeLTRB(self.x0, self.y + 10, self.x1, self.y + deep))
        fill(c, p, "sea", 0.6 * u if S["fill"] not in ("flat", "paper") else u, self.seed)
        pts = [(self.x0 + i * 60, self.y + 28 * math.sin((self.x0 + i * 60) / 260 + t * 2.4)) for i in range(int((self.x1 - self.x0) / 60) + 1)]
        line(c, pts, LW * 0.8, self.seed * 50 + boil(t), "sea_line", amp=3, u=u)
        if S["line"] == "none":
            c.drawPath(wpath(pts, 1, 0), paint(P["sea_line"], u, stroke=26))
        for row in (260, 480):
            pts = [(self.x0 + 200 + i * 60, self.y + row + 18 * math.sin((self.x0 + i * 60) / 200 - t * 2)) for i in range(int((self.x1 - self.x0 - 400) / 60))]
            if len(pts) > 1:
                if S["line"] == "none":
                    c.drawPath(wpath(pts, 1, 0), paint(P["sea_line"], 0.5 * u, stroke=14))
                else:
                    line(c, pts, 9, self.seed * 70 + row + boil(t), "sea_line", 0.6, amp=3, u=u)


class Hill:
    def __init__(self, x0, x1, H):
        self.x0, self.x1, self.H = x0, x1, H

    def y(self, x):
        if x <= self.x0 or x >= self.x1:
            return 0.0
        u = (x - self.x0) / (self.x1 - self.x0)
        return -self.H * (0.5 - 0.5 * math.cos(2 * math.pi * u))

    def slope(self, x):
        return (self.y(x + 5) - self.y(x - 5)) / 10


class HillDraw(Item):
    z = 4

    def __init__(self, hill, seed=3, t_in=-1):
        super().__init__(t_in)
        self.h, self.seed = hill, seed

    def bounds(self, res):
        return skia.Rect.MakeLTRB(self.h.x0 - 200, -self.h.H - 300, self.h.x1 + 200, 200)

    def draw(self, c, res, t):
        u = drawon(t, self.t_in)
        if u <= 0:
            return
        pts = [(x, self.h.y(x)) for x in range(int(self.h.x0), int(self.h.x1) + 1, 80)]
        fp = skia.Path(); fp.moveTo(*pts[0])
        for q in pts[1:]:
            fp.lineTo(*q)
        fp.close()
        fill(c, fp, "sand", (0.8 if S["fill"] not in ("flat", "paper") else 1.0) * drawon(t, self.t_in + 0.5, 0.5), self.seed)
        line(c, pts, LW, self.seed * 50 + boil(t), amp=5, u=u)


class Walls(Item):
    z = 8

    def __init__(self, x0, x1, H, t_fall=None, seed=4, t_in=-1):
        super().__init__(t_in)
        self.x0, self.x1, self.H, self.t_fall, self.seed = x0, x1, H, t_fall, seed
        self.n = int((x1 - x0) / 260)

    def bounds(self, res):
        return skia.Rect.MakeLTRB(self.x0 - 600, -self.H - 600, self.x1 + 600, 900)

    def draw(self, c, res, t):
        u = drawon(t, self.t_in, 1.2)
        if u <= 0:
            return
        fa = drawon(t, self.t_in + 0.6, 0.6)
        b = boil(t)
        x0, x1, H = self.x0, self.x1, self.H
        body = skia.Path(); body.addRect(skia.Rect.MakeLTRB(x0, -H, x1, 0))
        fill(c, body, "stone", fa, self.seed)
        line(c, [(x0, 0), (x0, -H), (x1, -H), (x1, 0)], LW, self.seed * 50 + b, amp=5, u=u)
        rng = random.Random(self.seed)
        brick = "ink" if S["fill"] not in ("flat", "paper") or S["figure"] == "silhouette" else "sand"
        if S["figure"] != "silhouette":
            for row in range(1, int(H / 240)):
                for k in range(3):
                    bx = x0 + rng.uniform(80, (x1 - x0) - 280)
                    by = -row * 240
                    if S["line"] == "none":
                        c.drawLine(bx, by, bx + 200, by, paint(tuple(int(v * 0.8) for v in P["stone"]), fa, stroke=16))
                    else:
                        line(c, [(bx, by), (bx + 200, by)], 9, self.seed + row * 7 + k + b, brick, 0.6, amp=3, u=u)
        gx = (x0 + x1) / 2
        gate = [(gx - 260, 0), (gx - 260, -520)] + [(gx + 260 * math.cos(math.pi - math.pi * i / 8), -520 - 260 * math.sin(math.pi * i / 8)) for i in range(1, 8)] + [(gx + 260, -520), (gx + 260, 0)]
        if S["line"] == "none" or S["figure"] == "silhouette":
            gp = wpath(gate, 1, 0, closed=True)
            c.drawPath(gp, paint((60, 40, 30) if S["figure"] != "silhouette" else (255, 160, 90), fa * (0.8 if S["figure"] != "silhouette" else 0.35)))
        line(c, gate, LW * 0.8, self.seed * 60 + b, amp=4, u=u)
        fall = ramp(t, self.t_fall, 1.4) if self.t_fall is not None else 0
        for i in range(self.n):
            if i % 2:
                continue
            mx = x0 + 40 + i * 260
            dx = dy = rot = 0
            if fall > 0:
                r = random.Random(i)
                g = clamp(fall * (1.0 + 0.6 * r.random()) - 0.1 * r.random())
                dy = 2400 * g * g; dx = r.uniform(-500, 500) * g; rot = r.uniform(-120, 120) * g
                if g >= 1:
                    continue
            c.save(); c.translate(mx + 90 + dx, -H - 90 + dy); c.rotate(rot)
            shape(c, [(-90, 90), (-90, -90), (90, -90), (90, 90)], self.seed * 70 + i + b, "stone", amp=4, u=u, fa=fa, width=LW * 0.8)
            c.restore()
        if fall > 0:
            pts = [(x0 + 500, -H), (x0 + 640, -H * 0.7), (x0 + 520, -H * 0.45), (x0 + 700, -H * 0.15)]
            crack = partial_path(wpath(pts, self.seed + b, 4), clamp(fall * 2))
            col = P["ink"] if S["figure"] != "silhouette" else (255, 160, 90)
            c.drawPath(crack, paint(col if S["line"] != "none" else (60, 40, 30), 1, stroke=LW * 0.9))


class Flag(Item):
    z = 12

    def __init__(self, x, y, t_in, h=1100, seed=5):
        super().__init__(t_in)
        self.x, self.y, self.h, self.seed = x, y, h, seed

    def draw(self, c, res, t):
        u = ease_out_cubic(ramp(t, self.t_in, 0.8))
        if u <= 0:
            return
        top = self.y - self.h * u
        pole = (90, 60, 40) if S["line"] == "none" else P["ink"]
        c.drawLine(self.x, self.y, self.x, top, paint(pole, 1, stroke=LW * 1.2))
        line(c, [(self.x, self.y), (self.x, top)], LW, self.seed * 50 + boil(t), amp=3)
        fw, fh = 560, 380
        wave = [(self.x + fw * i / 6, top + 18 * math.sin(i * 1.2 - t * 6)) for i in range(7)]
        p = skia.Path(); p.moveTo(*wave[0])
        for q in wave[1:]:
            p.lineTo(*q)
        for q in reversed(wave):
            p.lineTo(q[0], q[1] + fh)
        p.close()
        red = (200, 30, 36) if S["name"] not in ("newspaper",) else (50, 46, 40)
        if S.get("shadow"):
            c.save(); c.translate(20, 28); c.drawPath(p, paint((40, 26, 16), 0.3, blur=10)); c.restore()
        c.drawPath(p, paint(red))
        stroke(c, p, LW * 0.6, "ink", 1, 1, self.seed)
        cx, cy = self.x + fw * 0.42, top + fh / 2 + 10 * math.sin(t * 6)
        c.saveLayer()
        c.drawCircle(cx, cy, 110, paint((250, 248, 242)))
        cl = skia.Paint(AntiAlias=True); cl.setBlendMode(skia.BlendMode.kClear)
        c.drawCircle(cx + 36, cy, 92, cl)
        c.restore()
        star = skia.Path()
        for i in range(10):
            rr = 50 if i % 2 == 0 else 20
            a = -math.pi / 2 + i * math.pi / 5
            (star.moveTo if i == 0 else star.lineTo)(cx + 150 + rr * math.cos(a), cy + rr * math.sin(a))
        star.close(); c.drawPath(star, paint((250, 248, 242)))


def draw_ship(c, x, y, ang, s, seed, a=1.0):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    shape(c, [(-700, -260), (700, -260), (480, 0), (-480, 0)], seed, "wood", a=a, amp=6)
    if S["line"] != "none" and S["figure"] != "silhouette":
        for i in range(5):
            ox = -380 + i * 190
            line(c, [(ox, -120), (ox - 120, 120)], 10, seed + i, "ink", a, amp=3)
    mast = P["ink"] if S["line"] != "none" else (90, 60, 40)
    c.drawLine(0, -260, 0, -1300, paint(mast, a, stroke=LW * (1.6 if S["figure"] == "silhouette" else 1.0)))
    shape(c, [(0, -1250), (520, -820), (0, -420)], seed + 12, "sail", a=a, amp=6, width=LW * 0.8)
    c.restore()


class HillShip(Item):
    z = 20

    def __init__(self, hill, xa, xb, t0, t1):
        super().__init__(t0 - 0.5)
        self.h, self.xa, self.xb, self.t0, self.t1 = hill, xa, xb, t0, t1

    def bounds(self, res):
        return skia.Rect.MakeLTRB(self.xa - 3000, -self.h.H - 2200, self.xb + 1500, 800)

    def pos(self, t):
        x = self.xa + (self.xb - self.xa) * ease_in_out(ramp(t, self.t0, self.t1 - self.t0))
        return x, self.h.y(x)

    def draw(self, c, res, t):
        b = boil(t)
        x, y = self.pos(t)
        moving = self.t0 <= t <= self.t1
        ang = math.degrees(math.atan(self.h.slope(x)))
        bob = 20 * math.sin(t * 3) if x > self.h.x1 + 300 else 0
        draw_ship(c, x, y + bob, ang, 0.9, 900 + b)
        for i, off in enumerate((-820, -1260, -1700)):
            px = x + off
            py = self.h.y(px)
            pose = pose_push(t + i * 0.2) if moving else pose_cheer(t + i * 0.3) if t > self.t1 else pose_stand(t)
            k = ease_out_back(ramp(t, self.t_in + 0.1 * i, 0.35))
            if k > 0:
                draw_figure(c, px, py, 0.62 * k, pose, (i + 20) * 100 + b, 1, robe=("robe2", "robe3", "robe2")[i])


class SailShip(Item):
    z = 20

    def __init__(self, x0, x1, t0, t1, y=0):
        super().__init__(t0 - 0.4)
        self.x0, self.x1, self.t0, self.t1, self.y = x0, x1, t0, t1, y

    def bounds(self, res):
        return skia.Rect.MakeLTRB(self.x0 - 1200, self.y - 2400, self.x1 + 1200, self.y + 600)

    def pos(self, t):
        return self.x0 + (self.x1 - self.x0) * ramp(t, self.t0, self.t1 - self.t0), self.y + 25 * math.sin(t * 2.6)

    def draw(self, c, res, t):
        b = boil(t)
        a = ramp(t, self.t_in, 0.4)
        x, y = self.pos(t)
        draw_figure(c, x - 250, y - 230, 0.55, pose_wave(t), 3000 + b, -1, turban=True, a=a)
        draw_ship(c, x, y + 60, 3 * math.sin(t * 2.6), 0.75, 3100 + b, a=a)


class Outline(Item):
    z = 6

    def __init__(self, data, cx, cy, K, t_in, dur=1.4, seed=7):
        super().__init__(t_in)
        self.rings = [[(cx + p[0] * K, cy + p[1] * K) for p in r] for rr in data["regions"].values() for r in rr]
        self.rings = [r for r in self.rings if len(r) > 12]
        self.dur, self.seed = dur, seed
        xs = [p[0] for r in self.rings for p in r]; ys = [p[1] for r in self.rings for p in r]
        self.box = skia.Rect.MakeLTRB(min(xs), min(ys), max(xs), max(ys))

    def bounds(self, res):
        return self.box.makeOutset(400, 400)

    def draw(self, c, res, t):
        u = ramp(t, self.t_in, self.dur)
        if u <= 0:
            return
        b = boil(t)
        path = skia.Path()
        for i, r in enumerate(self.rings):
            pts = r[:: max(1, len(r) // 220)]
            path.addPath(wpath(pts, self.seed * 1000 + i * 31 + b, 10, step=1e9, closed=True))
        h = ramp(t, self.t_in + self.dur * 0.6, 0.6)
        if S["line"] == "none" or S["fill"] in ("flat", "paper", "wash") or S["figure"] == "silhouette":
            if S["line"] == "none":
                h = ease_out_cubic(u)
            fill(c, path, "map", h * (0.85 if S["fill"] != "wash" else 1.0), self.seed)
        else:
            c.save(); c.clipPath(path, skia.ClipOp.kIntersect, True)
            c.drawPath(path, paint(P["map"], 0.14 * h))
            bx = self.box
            x = bx.left() - bx.height()
            while x < bx.right():
                c.drawLine(x, bx.bottom(), x + bx.height(), bx.top(), paint(P["map"], 0.5 * h, stroke=12))
                x += 170
            c.restore()
        stroke(c, partial_path(path, u), LW, "ink", 1, 1, self.seed)


class Chart(Item):
    z = 10

    def __init__(self, x0, y0, w, h, t_in, t_fall, fall_dur, seed=8):
        super().__init__(t_in)
        self.x0, self.y0, self.w, self.h, self.t_fall, self.fall_dur, self.seed = x0, y0, w, h, t_fall, fall_dur, seed
        self.rise = [(x0, y0 - h * 0.45), (x0 + w * 0.12, y0 - h * 0.7), (x0 + w * 0.22, y0 - h * 0.92)]
        self.fall = [self.rise[-1], (x0 + w * 0.4, y0 - h * 0.74), (x0 + w * 0.55, y0 - h * 0.62), (x0 + w * 0.7, y0 - h * 0.4),
                     (x0 + w * 0.85, y0 - h * 0.28), (x0 + w * 0.97, y0 - h * 0.06)]

    def bounds(self, res):
        return skia.Rect.MakeLTRB(self.x0 - 600, self.y0 - self.h - 900, self.x0 + self.w + 600, self.y0 + 600)

    def peak(self):
        return self.rise[-1]

    def draw(self, c, res, t):
        b = boil(t)
        u = ease_out_cubic(ramp(t, self.t_in, 0.5))
        if u <= 0:
            return
        x0, y0, w, h = self.x0, self.y0, self.w, self.h
        axis_role = "ink" if S["name"] != "flat" else "stone"
        def draw(pts, role, width, uu, seed):
            if S["line"] == "none":
                c.drawPath(partial_path(wpath(pts, 1, 0), uu), paint(P[role], 1, stroke=width * 1.6))
            else:
                stroke(c, wpath(pts, seed, 5), width, role, 1, uu, seed)
        draw([(x0, y0 - h), (x0, y0), (x0 + w, y0)], axis_role, LW, u, self.seed * 50 + b)
        r = ramp(t, self.t_in + 0.3, 0.6)
        if r > 0:
            draw(self.rise, axis_role, LW * 1.3, r, self.seed * 60 + b)
        f = ease_in_out(ramp(t, self.t_fall, self.fall_dur))
        if f > 0:
            draw(self.fall, "accent" if S["name"] != "newspaper" else "ink", LW * 1.5, f, self.seed * 70 + b)


class HandText(Item):
    z = 40

    def __init__(self, text, x, y, size, t_in, dur=0.6, role="hand", font="hand", align="center", t_out=None):
        super().__init__(t_in, t_out)
        self.text, self.x, self.y, self.size, self.dur, self.font, self.role, self.align = text, x, y, size * S.get("text_scale", 1.0), dur, font, role, align

    def draw(self, c, res, t):
        u = ramp(t, self.t_in, self.dur)
        if u <= 0:
            return
        a = self.fade(t)
        if S["figure"] == "silhouette" or S["name"] == "pixel":
            draw_text(c, res, self.text, self.x + 8, self.y + 10, self.size, self.font, (0, 0, 0), 0.5 * a, 0.02, self.align, reveal=len(self.text) * u + 0.999)
        draw_text(c, res, self.text, self.x, self.y, self.size, self.font, P[self.role], a, 0.02, self.align, reveal=len(self.text) * u + 0.999)


def big_text(text, x, y, size, t_in, role="text", **kw):
    if kw.get("bar") is not None:
        kw["bar"] = P["hilite"]
        role = "hilite_text"
    shadow = S["figure"] == "silhouette" or S["name"] == "pixel"
    return BigText(text, x, y, size * S.get("text_scale", 1.0), t_in, rgb=P[role], shadow=shadow, grunge=S.get("grunge", False), **kw)


class Panel(Item):
    """Miniature style: a gold-ruled panel with a patterned border around one scene."""
    z = -2

    def __init__(self, x0, y0, x1, y1, seed=1):
        super().__init__(-1)
        self.r = skia.Rect.MakeLTRB(x0, y0, x1, y1)
        self.seed = seed

    def bounds(self, res):
        return self.r.makeOutset(300, 300)

    def draw(self, c, res, t):
        r = self.r
        c.drawRect(r.makeOutset(170, 170), paint((122, 30, 26)))
        c.drawRect(r.makeOutset(170, 170), paint((196, 152, 48), 1, stroke=30))
        c.drawRect(r, paint((240, 226, 190)))
        c.drawRect(r.makeOutset(60, 60), paint((196, 152, 48), 1, stroke=18))
        c.drawRect(r, paint((70, 40, 24), 1, stroke=10))
        step = 340
        for edge in range(4):
            n = int((r.width() if edge < 2 else r.height()) / step)
            for i in range(n + 1):
                if edge == 0:
                    x, y = r.left() + i * step, r.top() - 115
                elif edge == 1:
                    x, y = r.left() + i * step, r.bottom() + 115
                elif edge == 2:
                    x, y = r.left() - 115, r.top() + i * step
                else:
                    x, y = r.right() + 115, r.top() + i * step
                d = skia.Path(); d.moveTo(x, y - 40); d.lineTo(x + 40, y); d.lineTo(x, y + 40); d.lineTo(x - 40, y); d.close()
                c.drawPath(d, paint((226, 190, 90)))
                c.drawCircle(x + step / 2 if edge < 2 else x, y if edge < 2 else y + step / 2, 14, paint((240, 226, 190)))


class Callout(Item):
    """Blueprint style: a leader line from a point to a typed label."""
    z = 45

    def __init__(self, x, y, lx, ly, text, t_in, size=170):
        super().__init__(t_in)
        self.x, self.y, self.lx, self.ly, self.text, self.size = x, y, lx, ly, text, size

    def draw(self, c, res, t):
        u = ramp(t, self.t_in, 0.6)
        if u <= 0:
            return
        line(c, [(self.x, self.y), (self.lx, self.ly), (self.lx + (300 if self.lx >= self.x else -300), self.ly)], 8, 1, "accent", 1, amp=0, u=u)
        c.drawCircle(self.x, self.y, 22, paint(P["accent"], u))
        if u > 0.7:
            al = "left" if self.lx >= self.x else "right"
            draw_text(c, res, self.text, self.lx + (330 if al == "left" else -330), self.ly + self.size * 0.35, self.size, "hand", P["accent"], 1, 0.05, al,
                      reveal=len(self.text) * ramp(t, self.t_in + 0.4, 0.4) + 0.999)


# ---------------------------------------------------------------- whole-frame finishes
def _pixel_post(img):
    h, w = img.shape[:2]
    cell = max(4, w // 240)
    small = Image.fromarray(img).resize((w // cell, h // cell), Image.BOX)
    pal = Image.new("P", (1, 1))
    cols = [24, 20, 40, 255, 255, 255, 92, 148, 252, 140, 196, 255, 32, 96, 220, 80, 184, 72, 60, 150, 52, 196, 180, 160, 150, 136, 120,
            252, 216, 168, 252, 200, 150, 140, 76, 36, 228, 40, 52, 255, 236, 80, 40, 80, 200, 250, 150, 60, 110, 90, 80, 200, 200, 210]
    pal.putpalette(cols + [0] * (768 - len(cols)))
    q = small.quantize(palette=pal, dither=Image.Dither.NONE).convert("RGB")
    return np.asarray(q.resize((w // cell * cell, h // cell * cell), Image.NEAREST).resize((w, h), Image.NEAREST))


_HT = {}


def _halftone_post(img):
    h, w = img.shape[:2]
    cell = max(4, w // 260)
    key = (h, w)
    if key not in _HT:
        yy, xx = np.mgrid[0:h, 0:w]
        dx = (xx % cell) - cell / 2 + 0.5; dy = (yy % cell) - cell / 2 + 0.5
        _HT[key] = np.sqrt(dx * dx + dy * dy).astype(np.float32)
    lum = np.asarray(Image.fromarray(img).convert("L").resize((w // cell + 1, h // cell + 1), Image.BOX), np.float32) / 255
    r = cell * 0.72 * np.sqrt(np.clip(1 - lum, 0, 1))
    rf = np.repeat(np.repeat(r, cell, 0), cell, 1)[:h, :w]
    ink = (_HT[key] < rf).astype(np.float32)[..., None]
    paper = np.array([228, 218, 192], np.float32); inkc = np.array([34, 28, 22], np.float32)
    out = paper * (1 - ink) + inkc * ink
    out = out * 0.85 + img.astype(np.float32) * 0.15 * np.array([1.0, 0.96, 0.86], np.float32)
    return np.clip(out, 0, 255).astype(np.uint8)


_orig_post = engine.Renderer.post


def _post(self, img, n):
    out = _orig_post(self, img, n)
    hook = getattr(self.film, "post_hook", None)
    return hook(out) if hook else out


engine.Renderer.post = _post


# ---------------------------------------------------------------- the film
def build(doc, name):
    use(name)
    L, E, W = doc.L, doc.E, doc.W
    film = Film(E(8) + 2.2, fps=30, look=dict(S["look"]))
    cue = film.cue
    if S.get("post") == "pixel":
        film.post_hook = _pixel_post
    elif S.get("post") == "halftone":
        film.post_hook = _halftone_post

    def cam(t, x, y, z, rot=0.0):
        film.cam(t, x, y, z, rot)

    def tin(t):
        return t if S.get("drawon") else -1

    WX0, WX1, WH = 2700, 4700, 1900
    hill = Hill(6900, 10300, 1500)
    MX, MY, K = 17200, -1500, 8200
    CX0, CY0, CW, CH = 21900, 300, 4300, 3000
    SX0 = 31000

    if S.get("sky"):
        film.add(Sky(-30000, 70000, -16000, 14000, suns=((8600, -900, 900), (33500, -700, 800))))
    if S.get("panels"):
        for i, (a, b_) in enumerate(((-2600, 5600), (5900, 12700), (13300, 21300), (21500, 27500), (28000, 36000))):
            film.add(Panel(a, -4200, b_, 1100, seed=i))

    film.add(Ground(-3500, 6900, seed=1, t_in=tin(-0.2)))
    film.add(HillDraw(hill, t_in=tin(L(3) - 0.6)))
    film.add(Sea(10300, 12400, t_in=tin(L(3) - 0.3)))
    film.add(Walls(WX0, WX1, WH, t_fall=W(4, "fell") - 0.1, t_in=tin(L(1) + 1.2)))

    # 1-2: the sultan walks to the walls
    arrive = W(2, "walls")
    def sx(t):
        return -1600 + (WX0 - 330 + 1600) * ease_in_out(ramp(t, L(1) + 0.2, arrive - L(1) - 0.2)) - 160 * math.sin(math.pi * ramp(t, arrive, 0.5))
    def spose(t):
        if t < arrive:
            return pose_walk(t)
        if t < arrive + 0.6:
            return pose_bump(t)
        if t < W(2, "thousand"):
            return pose_stand(t)
        return dict(pose_stand(t), arms=(150, 12))
    film.add(Figure(sx, 0, 1.0, spose, t_in=L(1) - 0.3, t_out=E(3) - 0.2, turban=True, seed=1))
    news = bool(S.get("headlines"))
    if not news:
        film.add(big_text("1453", 300, -2150, 700, W(1, "fourteen") - 0.1, hit=0.5))
    film.add(HandText("Mehmed II, age 21", -900, -1700 if not news else -1500, 230, W(1, "twenty") - 0.1))
    film.add(Counter((WX0 + WX1) / 2, -2900, 640 * S.get("text_scale", 1.0), 1000, W(2, "thousand") - 0.15, dur=0.9, rgb=P["text"],
                     caption="YEARS OLD", t_out=E(2) + 0.3))
    cue("impact", arrive + 0.05, 0.7)
    cam(0.0, -300, -1150, 0.8)
    cam(W(1, "sultan"), 300, -1200, 0.74)
    cam(E(1) - 0.3, 1200, -1200, 0.66)
    cam(L(2) + 0.4, 2600, -1300, 0.58)
    cam(E(2), 2900, -1350, 0.56)

    # 3: ships over the hill
    ship = film.add(HillShip(hill, 6100, 11200, L(3) + 0.2, E(3) + 0.9))
    film.add(HandText("over the hill!", 8600, -2700, 260, W(3, "hill") - 0.3))
    cam(L(3) + 0.55, 8500, -1100, 0.46)
    cam(E(3) + 0.1, 8900, -1150, 0.46)

    # 4: the city falls
    film.add(Figure(lambda t: WX0 + 560, -WH, 0.85, pose_cheer, t_in=W(4, "Ottomans") - 0.2, turban=True, seed=2))
    film.add(Flag(WX1 - 520, -WH, W(4, "Ottomans")))
    if not news:
        film.add(big_text("NEW CAPITAL", (WX0 + WX1) / 2, -3550, 520, W(4, "capital") - 0.1, bar=True, bar_h=0.92))
    cue("drop", W(4, "fell") - 0.05, 0.7)
    film.shake(W(4, "fell") + 0.2, 16, 0.5)
    cam(L(4) + 0.5, 3600, -1700, 0.5)
    cam(E(4) + 0.2, 3650, -1800, 0.48)

    # 5: three continents
    film.add(Outline(doc.map("o1600"), MX, MY, K, L(5) + 0.2, dur=1.5))
    cue("pencil", L(5) + 0.2, 0.8, dur=1.4)
    film.add(HandText("Europe", MX - 2700, MY - 2100, 280, W(5, "three") - 0.2, role="text"))
    film.add(HandText("Asia", MX + 2500, MY - 1500, 280, W(5, "three") + 0.1, role="text"))
    film.add(HandText("Africa", MX - 1700, MY + 2000, 280, W(5, "continents") - 0.1, role="text"))
    film.add(big_text("c. 1600", MX + 2600, MY + 2600, 380, L(5) + 1.0))
    film.add(Ground(MX + 3300, MX + 4500, y=0, seed=9, t_in=tin(L(5))))
    film.add(Figure(MX + 3900, 0, 0.8, pose_cheer, t_in=W(5, "height"), t_out=E(5) + 0.4, turban=True, seed=3))
    cam(L(5) + 0.6, MX + 400, -1150, 0.4)
    cam(E(5), MX + 500, -1150, 0.39)

    # 6: Vienna and decline
    chart = film.add(Chart(CX0, CY0, CW, CH, L(6) - 0.1, W(6, "two") - 0.2, E(6) - W(6, "two") + 0.6))
    px, py = chart.peak()
    film.add(HandText("Vienna 1683", px, py - 420, 240, W(6, "Vienna") - 0.15))
    xr = P["accent"] if S["name"] != "newspaper" else P["ink"]
    film.add(PenMark("strike", px, py - 30, 260, 260, t_in=W(6, "defeat"), dur=0.25, width=26, rgb=xr))
    film.add(PenMark("strike", px, py - 30, 260, -260, t_in=W(6, "defeat") + 0.12, dur=0.25, width=26, rgb=xr, seed=3))
    film.add(HandText("200 years", CX0 + CW * 0.66, CY0 - CH * 0.62, 220, W(6, "centuries") - 0.1, role="text"))
    film.add(Ground(CX0 + CW + 200, CX0 + CW + 1500, y=CY0, seed=10, t_in=tin(L(6))))
    film.add(Figure(CX0 + CW + 850, CY0, 0.8, lambda t: pose_slump(t) if t > W(6, "decline") - 0.2 else pose_stand(t),
                    t_in=L(6) + 0.2, t_out=E(6) + 0.5, turban=True, seed=4, face=-1))
    cue("drop", W(6, "decline") - 0.4, 0.6)
    cam(L(6) + 0.45, CX0 + 2400, -1350, 0.47)
    cam(E(6), CX0 + 2600, -1300, 0.46)

    # 7: 1922
    film.add(Sea(SX0 - 2000, SX0 + 9000, y=0, seed=11, t_in=tin(L(7) - 0.4)))
    film.add(Ground(SX0 - 3500, SX0 - 2000, seed=12, t_in=tin(L(7) - 0.4)))
    boat = film.add(SailShip(SX0 - 1100, SX0 + 3600, L(7) + 0.3, E(8) + 2.2))
    if not news:
        film.add(big_text("1922", SX0 + 600, -2500, 900, W(7, "nineteen") - 0.1, hit=0.5))
        film.add(HandText("the last sultan", SX0 + 600, -1750, 230, W(7, "last") - 0.1))
    cam(L(7) + 0.5, SX0, -1150, 0.52)
    cam(E(7), SX0 + 1600, -1100, 0.5)

    # style extras
    if S.get("callouts"):
        film.add(Callout(WX0 + 200, -WH + 300, WX0 - 700, -WH - 500, "LAND WALLS", L(2)))
        film.add(Callout(7600, -700, 6900, -2200, "GALLEY", L(3) + 0.8))
        film.add(Callout(9000, -1200, 10200, -2300, "HILL", W(3, "hill")))
        film.add(Callout(SX0 - 1100, -600, SX0 - 2200, -1700, "LAST VOYAGE", L(7) + 0.8))
    if S.get("headlines"):
        for x, y, size, t0, t1, txt in ((200, -2150, 260, L(1) + 0.1, E(2), "1453: A SULTAN OF 21 MARCHES"),
                                        (8700, -2350, 360, L(3) + 0.1, E(3) + 0.4, "SHIPS CROSS DRY LAND"),
                                        (3650, -3300, 420, L(4) + 0.1, None, "THE CITY FALLS"),
                                        (17300, -3450, 380, L(5) + 0.1, None, "AN EMPIRE ON THREE CONTINENTS"),
                                        (24700, -3250, 340, L(6) + 0.1, None, "ROUTED AT VIENNA, 1683"),
                                        (SX0 + 1300, -2550, 380, L(7) + 0.1, None, "1922: LAST SULTAN SAILS AWAY")):
            film.add(BigText(txt, x, y, size, t0, t_out=t1, rgb=P["ink"], shadow=False, grunge=False, rules=False, type_on=0.4))

    # 8: pull back, both ships
    sx_end, _ = ship.pos(E(3) + 1.0)
    bx8, _ = boat.pos(W(8, "ended"))
    film.add(PenMark("ellipse", sx_end, -700, 2700, 2200, t_in=W(8, "dragging") - 0.1, dur=0.6, width=34, seed=21, rgb=xr))
    film.add(PenMark("ellipse", bx8 - 100, -700, 2600, 2200, t_in=W(8, "ended") - 0.1, dur=0.6, width=34, seed=22, rgb=xr))
    film.add(big_text("THE OTTOMAN EMPIRE  1299-1922", 17600, -5300 if S.get("headlines") or S.get("panels") else -4600, 1300, E(8) - 0.1, hit=0.6))
    cam(L(8) + 0.4, 14000, -1600, 0.14)
    cam(E(8), 17600, -1900, 0.108)
    cam(film.duration, 17900, -1900, 0.104)

    film.fade_in, film.fade_out = 0.5, 1.0
    return film
