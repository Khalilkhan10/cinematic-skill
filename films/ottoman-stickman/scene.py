"""THE OTTOMAN EMPIRE, IN STICK FIGURES: about 30 s, voiced by Kokoro (bm_george).

A hand-drawn strip on paper, read left to right: the young sultan walks up to the walls of
Constantinople, his men push a warship over a hill, the walls crumble and the crescent flag goes
up, the empire's outline (c. 1600) draws on, a chart falls from the 1683 peak at Vienna, and the
last sultan sails away in 1922. The close pulls back to show both ships.

Every line is drawn in code with a little "boil" (the wobble redraws 8 times a second), like
hand-drawn animation. Times come from the voice (doc.L / doc.E / doc.W).
"""
import math
import random

import skia

from engine import (BigText, Counter, Film, Item, PenMark, clamp, draw_text, ease_in_out, ease_out_back,
                    ease_out_cubic, paint, partial_path, ramp)

INK = (34, 30, 28)
RED = (178, 38, 30)
SEA = (150, 190, 206)
SAND = (218, 200, 156)
STONE = (226, 218, 200)
WHITE = (250, 248, 242)
LW = 22                     # ink line width at stick scale 1
BOIL = 8                    # redraws of the wobble per second


def boil(t):
    return int(t * BOIL)


def jit(seed, k, amp):
    r = random.Random(seed * 7919 + k * 104729)
    return r.uniform(-amp, amp), r.uniform(-amp, amp)


def wpath(pts, seed, amp=6.0, step=140, closed=False):
    """A hand-drawn path through pts: subdivided, every point nudged, joined with smooth curves."""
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
    p = skia.Path()
    p.moveTo(*dense[0])
    for i in range(1, len(dense) - 1):
        mx, my = (dense[i][0] + dense[i + 1][0]) / 2, (dense[i][1] + dense[i + 1][1]) / 2
        p.quadTo(dense[i][0], dense[i][1], mx, my)
    p.lineTo(*dense[-1])
    if closed:
        p.close()
    return p


def wline(c, pts, width, seed, rgb=INK, a=1.0, amp=6.0, closed=False):
    c.drawPath(wpath(pts, seed, amp, closed=closed), paint(rgb, a, stroke=width))


def wcircle(c, x, y, r, width, seed, rgb=INK, fill=None, a=1.0):
    pts = [(x + r * math.cos(2 * math.pi * i / 14), y + r * math.sin(2 * math.pi * i / 14)) for i in range(14)]
    p = wpath(pts, seed, r * 0.04, step=1e9, closed=True)
    if fill:
        c.drawPath(p, paint(fill, a))
    c.drawPath(p, paint(rgb, a, stroke=width))


# ---------------------------------------------------------------- stick figures
def pose_walk(t, speed=2.2, lean=4):
    ph = t * speed * 2 * math.pi
    s = math.sin(ph)
    return dict(legs=(26 * s, -26 * s), arms=(18 - 28 * s, 18 + 28 * s), lean=lean, bob=abs(math.cos(ph)) * 18)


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


def draw_stick(c, x, y, s, p, seed, face=1, turban=False, rgb=INK, a=1.0):
    """A stick figure with its feet at (x, y). face=1 looks right, -1 left. Angles in degrees."""
    r = math.radians
    w = LW * s
    hip = (x, y - 430 * s - p.get("bob", 0) * s)
    feet = [(hip[0] + face * 440 * s * math.sin(r(g)), hip[1] + 440 * s * math.cos(r(g))) for g in p["legs"]]
    feet = [(fx, min(fy, y)) for fx, fy in feet]
    ln = r(p["lean"])
    neck = (hip[0] + face * 340 * s * math.sin(ln), hip[1] - 340 * s * math.cos(ln))
    sh = (hip[0] + 0.82 * (neck[0] - hip[0]), hip[1] + 0.82 * (neck[1] - hip[1]))
    hands = [(sh[0] + face * 330 * s * math.sin(r(b)), sh[1] + 330 * s * math.cos(r(b))) for b in p["arms"]]
    hl = ln + (0.5 if p.get("head_down") else 0)
    head = (neck[0] + face * 135 * s * math.sin(hl), neck[1] - 135 * s * math.cos(hl))
    for i, f in enumerate(feet):
        wline(c, [hip, f], w, seed + i, rgb, a, amp=4 * s)
    wline(c, [hip, neck], w, seed + 3, rgb, a, amp=4 * s)
    for i, h in enumerate(hands):
        wline(c, [sh, h], w, seed + 5 + i, rgb, a, amp=4 * s)
    wcircle(c, *head, 118 * s, w, seed + 9, rgb, fill=WHITE, a=a)
    c.drawCircle(head[0] + face * 50 * s, head[1] - 14 * s, 13 * s, paint(rgb, a))
    if turban:
        tx, ty = head[0], head[1] - 105 * s
        oval = skia.Rect.MakeLTRB(tx - 140 * s, ty - 120 * s, tx + 140 * s, ty + 60 * s)
        c.drawOval(oval, paint(WHITE, a))
        c.drawOval(oval, paint(rgb, a, stroke=w * 0.8))
        wline(c, [(tx - 110 * s, ty - 10 * s), (tx + 110 * s, ty - 40 * s)], w * 0.5, seed + 11, rgb, a, amp=3 * s)
        c.drawCircle(tx + face * 30 * s, ty - 20 * s, 30 * s, paint(RED, a))


class Stick(Item):
    """A stick figure. x(t) and y(t) place its feet; pose(t) gives the pose dict."""
    z = 30

    def __init__(self, x, y, s, pose, t_in=0.0, t_out=None, face=1, turban=False, seed=1, pop=True):
        super().__init__(t_in, t_out)
        self.x = x if callable(x) else (lambda t, v=x: v)
        self.y = y if callable(y) else (lambda t, v=y: v)
        self.face = face if callable(face) else (lambda t, v=face: v)
        self.s, self.pose, self.turban, self.seed, self.pop = s, pose, turban, seed, pop

    def draw(self, c, res, t):
        a = self.fade(t)
        k = ease_out_back(ramp(t, self.t_in, 0.35)) if self.pop else 1.0
        if a <= 0 or k <= 0:
            return
        draw_stick(c, self.x(t), self.y(t), self.s * k, self.pose(t), self.seed * 100 + boil(t), self.face(t), self.turban, a=a)


# ---------------------------------------------------------------- scenery
class Ground(Item):
    z = 2

    def __init__(self, x0, x1, y=0, seed=1):
        super().__init__(-1)
        self.x0, self.x1, self.y, self.seed = x0, x1, y, seed

    def bounds(self, res):
        return skia.Rect.MakeLTRB(self.x0 - 100, self.y - 100, self.x1 + 100, self.y + 100)

    def draw(self, c, res, t):
        wline(c, [(self.x0, self.y), (self.x1, self.y)], LW, self.seed * 50 + boil(t), amp=5)
        rng = random.Random(self.seed)
        for i in range(int((self.x1 - self.x0) / 900)):          # a few grass ticks
            gx = self.x0 + 300 + i * 900 + rng.uniform(-200, 200)
            wline(c, [(gx, self.y), (gx + 40, self.y - 70)], 10, self.seed + i + boil(t), amp=3)


class Sea(Item):
    z = 3

    def __init__(self, x0, x1, y=0, seed=2):
        super().__init__(-1)
        self.x0, self.x1, self.y, self.seed = x0, x1, y, seed

    def bounds(self, res):
        return skia.Rect.MakeLTRB(self.x0 - 100, self.y - 200, self.x1 + 100, self.y + 900)

    def draw(self, c, res, t):
        c.drawRect(skia.Rect.MakeLTRB(self.x0, self.y + 10, self.x1, self.y + 700), paint(SEA, 0.55))
        pts = []
        n = int((self.x1 - self.x0) / 60)
        for i in range(n + 1):
            x = self.x0 + i * 60
            pts.append((x, self.y + 28 * math.sin(x / 260 + t * 2.4)))
        wline(c, pts, LW * 0.8, self.seed * 50 + boil(t), (60, 110, 140), amp=3)
        for row in (260, 480):
            pts = [(self.x0 + 200 + i * 60, self.y + row + 18 * math.sin((self.x0 + i * 60) / 200 - t * 2)) for i in range(int((self.x1 - self.x0 - 400) / 60))]
            if len(pts) > 1:
                wline(c, pts, 9, self.seed * 70 + row + boil(t), (90, 140, 165), 0.6, amp=3)


class Hill:
    """The hill's shape: a smooth bump from x0 to x1, height H, standing on y = 0."""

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

    def __init__(self, hill, seed=3):
        super().__init__(-1)
        self.h, self.seed = hill, seed

    def bounds(self, res):
        return skia.Rect.MakeLTRB(self.h.x0 - 200, -self.h.H - 300, self.h.x1 + 200, 200)

    def draw(self, c, res, t):
        pts = [(x, self.h.y(x)) for x in range(int(self.h.x0), int(self.h.x1) + 1, 80)]
        fill = skia.Path(); fill.moveTo(*pts[0])
        for p in pts[1:]:
            fill.lineTo(*p)
        fill.close()
        c.drawPath(fill, paint(SAND, 0.75))
        wline(c, pts, LW, self.seed * 50 + boil(t), amp=5)


class Walls(Item):
    """City walls with battlements; the merlons fall and a crack opens at t_fall."""
    z = 8

    def __init__(self, x0, x1, H, t_fall=None, seed=4):
        super().__init__(-1)
        self.x0, self.x1, self.H, self.t_fall, self.seed = x0, x1, H, t_fall, seed
        self.n = int((x1 - x0) / 260)

    def bounds(self, res):
        return skia.Rect.MakeLTRB(self.x0 - 600, -self.H - 600, self.x1 + 600, 900)

    def draw(self, c, res, t):
        b = boil(t)
        x0, x1, H = self.x0, self.x1, self.H
        c.drawRect(skia.Rect.MakeLTRB(x0, -H, x1, 0), paint(STONE))
        wline(c, [(x0, 0), (x0, -H), (x1, -H), (x1, 0)], LW, self.seed * 50 + b, amp=5)
        rng = random.Random(self.seed)
        for row in range(1, int(H / 240)):                       # a few bricks
            for k in range(3):
                bx = x0 + rng.uniform(80, (x1 - x0) - 280)
                by = -row * 240
                wline(c, [(bx, by), (bx + 200, by)], 9, self.seed + row * 7 + k + b, (110, 100, 90), 0.8, amp=3)
        gx = (x0 + x1) / 2                                       # the gate
        gate = [(gx - 260, 0), (gx - 260, -520)] + [(gx + 260 * math.cos(math.pi - math.pi * i / 8), -520 - 260 * math.sin(math.pi * i / 8)) for i in range(1, 8)] + [(gx + 260, -520), (gx + 260, 0)]
        wline(c, gate, LW * 0.8, self.seed * 60 + b, amp=4)
        fall = ramp(t, self.t_fall, 1.4) if self.t_fall is not None else 0
        for i in range(self.n):                                  # merlons
            mx = x0 + 40 + i * 260
            if i % 2:
                continue
            dx = dy = rot = 0
            if fall > 0:
                r = random.Random(i)
                g = clamp(fall * (1.0 + 0.6 * r.random()) - 0.1 * r.random())
                dy = 2400 * g * g; dx = r.uniform(-500, 500) * g; rot = r.uniform(-120, 120) * g
                if g >= 1:
                    continue
            c.save(); c.translate(mx + 90 + dx, -H - 90 + dy); c.rotate(rot)
            c.drawRect(skia.Rect.MakeLTRB(-90, -90, 90, 90), paint(STONE))
            wline(c, [(-90, 90), (-90, -90), (90, -90), (90, 90)], LW * 0.8, self.seed * 70 + i + b, amp=4)
            c.restore()
        if fall > 0:                                             # the crack
            pts = [(x0 + 500, -H), (x0 + 640, -H * 0.7), (x0 + 520, -H * 0.45), (x0 + 700, -H * 0.15)]
            c.drawPath(partial_path(wpath(pts, self.seed + b, 4), clamp(fall * 2)), paint(INK, 1, stroke=LW * 0.9))


class Flag(Item):
    """A pole that rises from (x, y) with the red crescent-and-star flag."""
    z = 12

    def __init__(self, x, y, t_in, h=1100, seed=5):
        super().__init__(t_in)
        self.x, self.y, self.h, self.seed = x, y, h, seed

    def draw(self, c, res, t):
        u = ease_out_cubic(ramp(t, self.t_in, 0.8))
        if u <= 0:
            return
        top = self.y - self.h * u
        wline(c, [(self.x, self.y), (self.x, top)], LW, self.seed * 50 + boil(t), amp=3)
        fw, fh = 560, 380
        wave = [(self.x + fw * i / 6, top + 18 * math.sin(i * 1.2 - t * 6)) for i in range(7)]
        p = skia.Path(); p.moveTo(*wave[0])
        for q in wave[1:]:
            p.lineTo(*q)
        for q in reversed(wave):
            p.lineTo(q[0], q[1] + fh)
        p.close()
        c.drawPath(p, paint(RED))
        c.drawPath(p, paint(INK, 1, stroke=LW * 0.6))
        cx, cy = self.x + fw * 0.42, top + fh / 2 + 10 * math.sin(t * 6)
        c.saveLayer()
        c.drawCircle(cx, cy, 110, paint(WHITE))
        cl = skia.Paint(AntiAlias=True); cl.setBlendMode(skia.BlendMode.kClear)
        c.drawCircle(cx + 36, cy, 92, cl)
        c.restore()
        star = skia.Path()
        for i in range(10):
            rr = 50 if i % 2 == 0 else 20
            a = -math.pi / 2 + i * math.pi / 5
            (star.moveTo if i == 0 else star.lineTo)(cx + 150 + rr * math.cos(a), cy + rr * math.sin(a))
        star.close(); c.drawPath(star, paint(WHITE))


def draw_ship(c, x, y, ang, s, seed, sail=RED, a=1.0):
    """A small galley with its keel at (x, y), tilted by ang degrees."""
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    hull = [(-700, -260), (700, -260), (480, 0), (-480, 0)]
    hp = wpath(hull, seed, 6, closed=True)
    c.drawPath(hp, paint((150, 104, 66), a))
    c.drawPath(hp, paint(INK, a, stroke=LW))
    for i in range(5):                                           # oars
        ox = -380 + i * 190
        wline(c, [(ox, -120), (ox - 120, 120)], 10, seed + i, INK, a, amp=3)
    wline(c, [(0, -260), (0, -1300)], LW, seed + 9, INK, a, amp=3)
    sp = wpath([(0, -1250), (520, -820), (0, -420)], seed + 12, 6, closed=True)
    c.drawPath(sp, paint(sail, a))
    c.drawPath(sp, paint(INK, a, stroke=LW * 0.8))
    c.restore()


class HillShip(Item):
    """The warship, pushed by stick men from the left sea over the hill into the right sea."""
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
        for i, off in enumerate((-820, -1260, -1700)):           # the men pushing behind it
            px = x + off
            py = self.h.y(px)
            pose = pose_push(t + i * 0.2) if moving else pose_cheer(t + i * 0.3) if t > self.t1 else pose_stand(t)
            k = ease_out_back(ramp(t, self.t_in + 0.1 * i, 0.35))
            if k > 0:
                draw_stick(c, px, py, 0.62 * k, pose, (i + 20) * 100 + b, 1)


class SailShip(Item):
    """The last sultan, waving, in a small ship sailing off to the right."""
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
        ang = 3 * math.sin(t * 2.6)
        draw_stick(c, x - 250, y - 230, 0.55, pose_wave(t), 3000 + b, -1, turban=True, a=a)
        draw_ship(c, x, y + 60, ang, 0.75, 3100 + b, a=a)


class Outline(Item):
    """The empire's outline from historical-basemaps, drawn on in ink, then hatched in red."""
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
        h = ramp(t, self.t_in + self.dur * 0.7, 0.6)
        if h > 0:
            c.save(); c.clipPath(path, skia.ClipOp.kIntersect, True)
            c.drawPath(path, paint(RED, 0.16 * h))
            bx = self.box
            k = 0
            x = bx.left() - bx.height()
            while x < bx.right():
                c.drawLine(x, bx.bottom(), x + bx.height(), bx.top(), paint(RED, 0.55 * h, stroke=12))
                x += 170; k += 1
            c.restore()
        c.drawPath(partial_path(path, u), paint(INK, 1, stroke=LW))


class Chart(Item):
    """Axes and a line rising to the 1683 peak, then falling for two centuries."""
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
        c.drawPath(partial_path(wpath([(x0, y0 - h), (x0, y0), (x0 + w, y0)], self.seed * 50 + b, 5), u), paint(INK, 1, stroke=LW))
        r = ramp(t, self.t_in + 0.3, 0.6)
        if r > 0:
            c.drawPath(partial_path(wpath(self.rise, self.seed * 60 + b, 5), r), paint(INK, 1, stroke=LW * 1.3))
        f = ease_in_out(ramp(t, self.t_fall, self.fall_dur))
        if f > 0:
            c.drawPath(partial_path(wpath(self.fall, self.seed * 70 + b, 5), f), paint(RED, 1, stroke=LW * 1.4))


class HandText(Item):
    """Handwritten words that write themselves on."""
    z = 40

    def __init__(self, text, x, y, size, t_in, dur=0.6, font="hand", rgb=INK, align="center"):
        super().__init__(t_in)
        self.text, self.x, self.y, self.size, self.dur, self.font, self.rgb, self.align = text, x, y, size, dur, font, rgb, align

    def draw(self, c, res, t):
        u = ramp(t, self.t_in, self.dur)
        if u <= 0:
            return
        draw_text(c, res, self.text, self.x, self.y, self.size, self.font, self.rgb, 1.0, 0.02, self.align, reveal=len(self.text) * u + 0.999)


def ink_text(text, x, y, size, t_in, rgb=INK, **kw):
    return BigText(text, x, y, size, t_in, rgb=rgb, shadow=False, grunge=False, **kw)


# ---------------------------------------------------------------- the film
def build_film(doc):
    L, E, W = doc.L, doc.E, doc.W
    film = Film(E(8) + 2.2, fps=30, look="paper")
    film.look["vignette"] = 0.3
    cue = film.cue

    def cam(t, x, y, z, rot=0.0):
        film.cam(t, x, y, z, rot)

    # ---- the ground, the walls, the hill and the seas, left to right
    WX0, WX1, WH = 2700, 4700, 1900
    hill = Hill(6900, 10300, 1500)
    film.add(Ground(-3500, 6900, seed=1))
    film.add(HillDraw(hill))
    film.add(Sea(10300, 12400))
    walls = film.add(Walls(WX0, WX1, WH, t_fall=W(4, "fell") - 0.1))

    # ============================================================ 1-2: the sultan walks to the walls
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
        return dict(pose_stand(t), arms=(150, 12))             # points up at the walls
    sultan = film.add(Stick(sx, 0, 1.0, spose, t_in=L(1) - 0.3, t_out=E(3) - 0.2, turban=True, seed=1))
    film.add(ink_text("1453", 300, -2150, 700, W(1, "fourteen") - 0.1, hit=0.5))
    film.add(HandText("Mehmed II, age 21", -900, -1700, 230, W(1, "twenty") - 0.1, rgb=RED, align="center"))
    film.add(Counter((WX0 + WX1) / 2, -2900, 640, 1000, W(2, "thousand") - 0.15, dur=0.9, rgb=INK, caption="YEARS OLD", t_out=E(2) + 0.3))
    cue("impact", arrive + 0.05, 0.7)

    cam(0.0, -300, -1150, 0.8)
    cam(W(1, "sultan"), 300, -1200, 0.74)
    cam(E(1) - 0.3, 1200, -1200, 0.66)
    cam(L(2) + 0.4, 2600, -1300, 0.58)
    cam(E(2), 2900, -1350, 0.56)

    # ============================================================ 3: ships over the hill
    ship = film.add(HillShip(hill, 6100, 11200, L(3) + 0.2, E(3) + 0.9))
    film.add(HandText("over the hill!", 8600, -2700, 260, W(3, "hill") - 0.3, rgb=RED))
    cam(L(3) + 0.55, 8500, -1100, 0.46)
    cam(E(3) + 0.1, 8900, -1150, 0.46)

    # ============================================================ 4: the city falls
    film.add(Stick(lambda t: WX0 + 560, -WH, 0.85, lambda t: pose_cheer(t), t_in=W(4, "Ottomans") - 0.2, turban=True, seed=2))
    film.add(Flag(WX1 - 520, -WH, W(4, "Ottomans")))
    film.add(ink_text("NEW CAPITAL", (WX0 + WX1) / 2, -3550, 520, W(4, "capital") - 0.1, bar=(246, 206, 46), bar_h=0.92))
    cue("drop", W(4, "fell") - 0.05, 0.7)
    film.shake(W(4, "fell") + 0.2, 16, 0.5)
    cam(L(4) + 0.5, 3600, -1700, 0.5)
    cam(E(4) + 0.2, 3650, -1800, 0.48)

    # ============================================================ 5: three continents
    MX, MY, K = 17200, -1500, 8200
    film.add(Outline(doc.map("o1600"), MX, MY, K, L(5) + 0.2, dur=1.5))
    cue("pencil", L(5) + 0.2, 0.8, dur=1.4)
    film.add(HandText("Europe", MX - 2700, MY - 2100, 280, W(5, "three") - 0.2))
    film.add(HandText("Asia", MX + 2500, MY - 1500, 280, W(5, "three") + 0.1))
    film.add(HandText("Africa", MX - 1700, MY + 2000, 280, W(5, "continents") - 0.1))
    film.add(ink_text("c. 1600", MX + 2600, MY + 2600, 380, L(5) + 1.0))
    film.add(Ground(MX + 3300, MX + 4500, y=0, seed=9))
    film.add(Stick(MX + 3900, 0, 0.8, pose_cheer, t_in=W(5, "height"), t_out=E(5) + 0.4, turban=True, seed=3))
    cam(L(5) + 0.6, MX + 400, -1150, 0.4)
    cam(E(5), MX + 500, -1150, 0.39)

    # ============================================================ 6: Vienna and decline
    CX0, CY0, CW, CH = 21900, 300, 4300, 3000
    chart = film.add(Chart(CX0, CY0, CW, CH, L(6) - 0.1, W(6, "two") - 0.2, E(6) - W(6, "two") + 0.6))
    px, py = chart.peak()
    film.add(HandText("Vienna 1683", px, py - 420, 240, W(6, "Vienna") - 0.15, rgb=RED))
    film.add(PenMark("strike", px, py - 30, 260, 260, t_in=W(6, "defeat"), dur=0.25, width=26, rgb=RED))
    film.add(PenMark("strike", px, py - 30, 260, -260, t_in=W(6, "defeat") + 0.12, dur=0.25, width=26, rgb=RED, seed=3))
    film.add(HandText("200 years", CX0 + CW * 0.66, CY0 - CH * 0.62, 220, W(6, "centuries") - 0.1))
    film.add(Ground(CX0 + CW + 200, CX0 + CW + 1500, y=CY0, seed=10))
    film.add(Stick(CX0 + CW + 850, CY0, 0.8, lambda t: pose_slump(t) if t > W(6, "decline") - 0.2 else pose_stand(t),
                   t_in=L(6) + 0.2, t_out=E(6) + 0.5, turban=True, seed=4, face=-1))
    cue("drop", W(6, "decline") - 0.4, 0.6)
    cam(L(6) + 0.45, CX0 + 2400, -1350, 0.47)
    cam(E(6), CX0 + 2600, -1300, 0.46)

    # ============================================================ 7: 1922, the last sultan sails away
    SX0 = 31000
    film.add(Sea(SX0 - 2000, SX0 + 9000, y=0, seed=11))
    film.add(Ground(SX0 - 3500, SX0 - 2000, seed=12))
    boat = film.add(SailShip(SX0 - 1100, SX0 + 3600, L(7) + 0.3, E(8) + 2.2))
    film.add(ink_text("1922", SX0 + 600, -2500, 900, W(7, "nineteen") - 0.1, hit=0.5))
    film.add(HandText("the last sultan", SX0 + 600, -1750, 230, W(7, "last") - 0.1, rgb=RED))
    cam(L(7) + 0.5, SX0, -1150, 0.52)
    cam(E(7), SX0 + 1600, -1100, 0.5)

    # ============================================================ 8: pull back, both ships
    sx_end, _ = ship.pos(E(3) + 1.0)
    bx8, _ = boat.pos(W(8, "ended"))
    film.add(PenMark("ellipse", sx_end, -700, 2700, 2200, t_in=W(8, "dragging") - 0.1, dur=0.6, width=34, seed=21, rgb=RED))
    film.add(PenMark("ellipse", bx8 - 100, -700, 2600, 2200, t_in=W(8, "ended") - 0.1, dur=0.6, width=34, seed=22, rgb=RED))
    film.add(ink_text("THE OTTOMAN EMPIRE  1299-1922", 17600, -4600, 1300, E(8) - 0.1, hit=0.6))
    cam(L(8) + 0.4, 14000, -1600, 0.14)
    cam(E(8), 17600, -1900, 0.108)
    cam(film.duration, 17900, -1900, 0.104)

    film.fade_in, film.fade_out = 0.5, 1.0
    return film
