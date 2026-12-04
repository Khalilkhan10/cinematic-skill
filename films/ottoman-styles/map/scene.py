"""The 30 s Ottoman story as one animated map: the empire's territory grows and shrinks by year
(c. 1400, 1500, 1600, 1700, 1800, 1914), a year counter fixed to the screen ticks along, and
markers and routes land on the narrator's words. Extents: aourednik/historical-basemaps (approximate).
"""
from engine import (HILITE, WHITE, BigText, Counter, Film, GeoMap, Item, PenMark, Route, Stamp, XMarker,
                    _rings_path, draw_text, ease_in_out, paint, ramp)

K = 30000
LBL = dict(size=1.7, label_size=110)
WIDE = dict(size=5.0, label_size=260)
EMPIRE = (196, 62, 48)
DARK = (30, 26, 22)


class Extent(Item):
    z = 1

    def __init__(self, geomap, data, t_in, t_out=None, rgb=EMPIRE, alpha=0.82):
        super().__init__(t_in, t_out)
        self.path = _rings_path([r for rr in data["regions"].values() for r in rr], geomap.w)
        self.sheet = geomap.sheet().makeInset(70, 70)
        self.rgb, self.alpha = rgb, alpha
        self.box = self.path.getBounds().makeOutset(300, 300)

    def bounds(self, res):
        return self.box

    def draw(self, c, res, t):
        a = self.alpha * ease_in_out(ramp(t, self.t_in, 0.5)) * self.fade(t)
        if a <= 0:
            return
        c.save(); c.clipRect(self.sheet)
        c.drawPath(self.path, paint(self.rgb, a))
        c.drawPath(self.path, paint((250, 246, 238), min(1.0, a), stroke=10))
        c.restore()

    def fade(self, t):
        return 1.0 if self.t_out is None else 1 - ramp(t, self.t_out, 0.5)


class YearHUD(Item):
    """A year counter fixed to the top-left of the screen, whatever the camera does."""
    z = 90

    def __init__(self, film, keys):
        super().__init__(0.3)
        self.film, self.keys = film, keys

    def year(self, t):
        k = self.keys
        if t <= k[0][0]:
            return k[0][1]
        for (t0, y0), (t1, y1) in zip(k, k[1:]):
            if t < t1:
                return round(y0 + (y1 - y0) * ease_in_out(ramp(t, t0, t1 - t0)))
        return k[-1][1]

    def draw(self, c, res, t):
        cx, cy, z, rot = self.film.camera(t)
        x, y = cx - 1920 / z + 180 / z, cy - 1080 / z + 380 / z
        a = ramp(t, self.t_in, 0.4) * self.fade(t)
        if a <= 0:
            return
        c.drawRoundRect(__import__("skia").Rect.MakeXYWH(x - 60 / z, y - 300 / z, 980 / z, 400 / z), 30 / z, 30 / z, paint((20, 22, 28), 0.72 * a))
        draw_text(c, res, str(self.year(t)), x, y, 300 / z, "cond", HILITE, a, 0.04)
        draw_text(c, res, "YEAR", x + 640 / z, y - 10 / z, 110 / z, "cond", WHITE, 0.8 * a, 0.12)


def build_film(doc):
    L, E, W = doc.L, doc.E, doc.W
    film = Film(E(8) + 2.2, fps=30, look="slate")
    cue = film.cue
    med = film.add(GeoMap(doc.map("med"), K, look="explainer"))
    con, vie, malta = med.place("Constantinople"), med.place("Vienna"), med.place("Malta")
    cx, cy = con

    two = W(6, "two")
    ex = {y: doc.map(f"o{y}") for y in (1400, 1500, 1600, 1700, 1800, 1914)}
    film.add(Extent(med, ex[1400], 0.4, t_out=W(4, "fell")))
    film.add(Extent(med, ex[1500], W(4, "fell") - 0.2, t_out=L(5) + 0.4))
    film.add(Extent(med, ex[1600], L(5) + 0.2, t_out=two))
    film.add(Extent(med, ex[1700], two - 0.2, t_out=two + 0.8))
    film.add(Extent(med, ex[1800], two + 0.6, t_out=two + 1.6))
    film.add(Extent(med, ex[1914], two + 1.4, t_out=W(7, "nineteen") + 0.4))
    film.add(Extent(med, ex[1600], L(5) + 0.2, rgb=(196, 62, 48), alpha=0.18))        # ghost of the peak, from line 5 on

    hud = film.add(YearHUD(film, [(0.0, 1453), (L(5), 1453), (L(5) + 1.0, 1600), (W(6, "Vienna") - 0.4, 1600), (W(6, "Vienna"), 1683),
                            (two - 0.1, 1683), (two + 1.8, 1914), (W(7, "nineteen") - 0.3, 1914), (W(7, "nineteen") + 0.1, 1922)]))

    hud.t_out = E(8) - 0.8

    # 1-2: Constantinople and its walls
    film.add(XMarker(cx, cy, "CONSTANTINOPLE", t_in=W(1, "Constantinople") - 0.2, t_out=L(5), side="right", **LBL))
    film.add(BigText("MEHMED II, AGE 21", cx - 1400, cy - 1500, 300, W(1, "twenty") - 0.1, t_out=E(2), bar=HILITE, bar_h=0.92, rgb=DARK, shadow=False, grunge=False))
    film.add(PenMark("ellipse", cx, cy, 900, 900, t_in=W(2, "walls") - 0.1, dur=0.5, width=24, rgb=HILITE))
    film.add(Counter(cx + 1500, cy + 1500, 460, 1000, W(2, "thousand") - 0.15, dur=0.9, caption="YEARS OF WALLS", t_out=E(2) + 0.3))
    cam = film.cam
    cam(0.0, cx - 1500, cy - 600, 0.32)
    cam(W(1, "Constantinople"), cx - 200, cy, 0.42)
    cam(E(1), cx, cy, 0.55)
    cam(L(2) + 0.4, cx + 400, cy + 300, 0.62)
    cam(E(2), cx + 450, cy + 350, 0.64)

    # 3: ships overland (schematic: the real haul was a few kilometres)
    film.add(Route((cx + 700, cy + 120), (cx - 120, cy - 240), t_in=L(3) + 0.3, dur=1.8, bend=0.5, width=34))
    film.add(BigText("SHIPS HAULED OVERLAND", cx + 300, cy + 700, 160, W(3, "dragged") - 0.1, t_out=E(3) + 0.4, rgb=WHITE, grunge=False))
    film.add(BigText("SCHEMATIC", cx + 300, cy + 870, 90, W(3, "dragged"), t_out=E(3) + 0.4, rgb=(220, 220, 220), grunge=False))
    cam(L(3) + 0.5, cx + 300, cy + 300, 0.85)
    cam(E(3), cx + 300, cy + 300, 0.88)

    # 4: the city falls, the new capital
    film.add(Stamp("CONQUERED", cx + 300, cy - 500, size=200, rot=-8, t_in=W(4, "fell") - 0.1))
    film.add(BigText("NEW CAPITAL", cx, cy + 900, 260, W(4, "capital") - 0.1, t_out=L(5) + 0.3, bar=HILITE, bar_h=0.92, rgb=DARK, shadow=False, grunge=False))
    cam(L(4) + 0.3, cx, cy, 0.7)
    cam(E(4), cx, cy + 200, 0.6)

    # 5: three continents
    for txt, x, y, w in (("EUROPE", -6500, -1500, "three"), ("ASIA", 9000, -1500, "three"), ("AFRICA", -4000, 6500, "continents")):
        film.add(BigText(txt, x, y, 1500, W(5, w) - 0.1 + (0.3 if txt == "ASIA" else 0), t_out=two + 1.0, rgb=WHITE, grunge=False))
    cam(L(5) + 0.6, 0, 1050, 0.125)
    cam(E(5), 0, 1050, 0.124)

    # 6: Vienna, then decline
    film.add(XMarker(*vie, "VIENNA 1683", t_in=W(6, "Vienna") - 0.2, t_out=two + 1.0, side="right", **LBL))
    film.add(Route(con, vie, t_in=L(6) - 0.2, dur=0.8, bend=-0.1, width=40, rgb=(236, 120, 96), t_out=two + 0.6))
    film.add(PenMark("strike", vie[0], vie[1], 600, 600, t_in=W(6, "defeat"), dur=0.2, width=40, t_out=two + 0.6))
    film.add(PenMark("strike", vie[0], vie[1], 600, -600, t_in=W(6, "defeat") + 0.12, dur=0.2, width=40, seed=3, t_out=two + 0.6))
    cam(L(6) + 0.3, -1300, -4300, 0.3)
    cam(two - 0.1, -1300, -4100, 0.28)
    cam(two + 0.7, 0, 1000, 0.13)
    cam(E(6), 0, 1050, 0.124)

    # 7: 1922, the last sultan leaves for Malta
    film.add(XMarker(*malta, "MALTA", t_in=W(7, "sailed") - 0.4, side="left", **WIDE))
    film.add(Route(con, malta, t_in=W(7, "last") - 0.1, dur=1.6, bend=0.18, width=46))
    film.add(BigText("LAST SULTAN, NOV 1922", (cx + malta[0]) / 2, 2900, 800, W(7, "last"), rgb=WHITE, grunge=False))
    cue("whoosh", W(7, "sailed"), 0.6)
    cam(L(7) + 0.4, (cx + malta[0]) / 2, -300, 0.26)
    cam(E(7), (cx + malta[0]) / 2, -200, 0.25)

    # 8: pull back, title
    film.add(BigText("THE OTTOMAN EMPIRE  1299-1922", 0, -8700, 1400, E(8) - 0.3, rgb=WHITE, hit=0.6, grunge=False))
    cam(L(8) + 0.6, 0, -200, 0.13)
    cam(E(8), 0, -300, 0.108)
    cam(film.duration, 0, -300, 0.104)

    film.fade_in, film.fade_out = 0.5, 1.0
    return film
