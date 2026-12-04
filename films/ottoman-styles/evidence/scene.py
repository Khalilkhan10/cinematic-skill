"""The 30 s Ottoman story as an evidence board: pinned photos, red string to a map, stamps and counters,
one continuous camera. Photos and layout come from the ottoman-empire documentary (see credits.md).
"""
from engine import (HILITE, RUST, WHITE, BigText, Counter, Film, GeoMap, Item, PenMark, Print, Stamp,
                    StringLine, XMarker, _rings_path, ease_in_out, paint, ramp)

K = 30000
LBL = dict(size=2.6, label_size=150)
DARK = (30, 26, 22)
CA = (1500, -12700)      # 1453: above the map, over Constantinople
CD = (-9200, -12600)     # Vienna 1683: above the map, over Vienna
CE = (3000, 14100)       # 1922: below the map


class Extent(Item):
    z = 1

    def __init__(self, geomap, data, rgb, t_in, t_out=None, alpha=0.82):
        super().__init__(t_in, t_out)
        self.path = _rings_path([r for rr in data["regions"].values() for r in rr], geomap.w)
        self.sheet = geomap.sheet().makeInset(70, 70)
        self.rgb, self.alpha = rgb, alpha
        self.box = self.path.getBounds().makeOutset(300, 300)

    def bounds(self, res):
        return self.box

    def draw(self, c, res, t):
        a = self.alpha * ease_in_out(ramp(t, self.t_in, 0.7)) * self.fade(t)
        if a <= 0:
            return
        c.save(); c.clipRect(self.sheet)
        c.drawPath(self.path, paint(self.rgb, a))
        c.drawPath(self.path, paint((250, 246, 238), min(1.0, a * 0.9), stroke=10))
        c.restore()


def build_film(doc):
    L, E, W = doc.L, doc.E, doc.W
    film = Film(E(8) + 2.2, fps=30, look="wall")
    cue = film.cue

    def cam(t, x, y, z, rot=0.0):
        film.shot(t, x, y, z, rot, radius=1500 / z, strength=0.55 if z > 0.3 else 0.15)

    med = film.add(GeoMap(doc.map("med"), K, look="period"))
    con, vie = med.place("Constantinople"), med.place("Vienna")
    ax, ay = CA

    # 1: the sultan, 1453
    film.add(BigText("1453", ax - 1250, ay - 400, 620, L(1) - 0.1, t_out=L(2) + 0.2, type_on=0.4, bar=HILITE, bar_h=0.92, rgb=DARK, shadow=False))
    film.add(Print("P02", ax + 700, ay - 100, 1700, rot=1.6, t_in=L(1) + 0.2, label="MEHMED II · AGE 21", label_t=W(1, "twenty")))
    film.add(XMarker(*con, "CONSTANTINOPLE", t_in=W(1, "Constantinople") - 0.1, side="left", **LBL))
    cam(0.0, ax + 700, ay - 900, 0.9, -0.8)
    cam(W(1, "twenty") + 0.3, ax + 700, ay - 200, 0.85, 0.3)
    cam(E(1) - 0.2, ax - 500, ay - 200, 0.6, 0.0)

    # 2: walls, a thousand years
    film.add(Print("P01", ax - 3100, ay + 200, 3000, rot=-1.4, t_in=L(2) - 0.4, label="THE LAND WALLS, BUILT c. 413", label_t=W(2, "walls")))
    film.add(StringLine(con, (ax - 3100, ay + 1300), t_in=W(2, "walls"), dur=0.8, sag=0.03, width=18, persist=True))
    film.add(Counter(ax - 3100, ay - 1400, 560, 1000, W(2, "thousand") - 0.15, dur=0.9, caption="YEARS STANDING"))
    cam(L(2) + 0.4, ax - 3100, ay - 300, 0.72, -0.6)
    cam(E(2), ax - 3100, ay - 200, 0.75, -0.4)

    # 3: ships over a hill
    film.add(Counter(ax + 700, ay + 2650, 640, 70, W(3, "dragged") - 0.1, dur=0.9, prefix="~", caption="WARSHIPS DRAGGED OVERLAND"))
    film.add(PenMark("underline", ax + 700, ay + 2900, 2200, t_in=W(3, "hill") - 0.1, dur=0.4, width=22))
    cam(L(3) + 0.3, ax + 700, ay + 1700, 0.6, 0.2)
    cam(E(3), ax + 700, ay + 1850, 0.62, 0.0)

    # 4: the city falls
    film.add(Print("P03", ax + 4000, ay - 100, 1900, rot=-1.2, t_in=L(4) - 0.1, label="PAINTING: FAUSTO ZONARO", label_t=L(4) + 0.5))
    film.add(Stamp("CONQUERED", ax + 4000, ay + 500, size=300, rot=-8, t_in=W(4, "fell") - 0.1))
    film.add(BigText("NEW CAPITAL", ax + 4000, ay + 2100, 360, W(4, "capital") - 0.1, bar=HILITE, bar_h=0.92, rgb=DARK, shadow=False))
    cam(L(4) + 0.4, ax + 4000, ay + 500, 0.8, -0.4)
    cam(E(4), ax + 4000, ay + 700, 0.82, -0.6)

    # 5: three continents
    film.add(Extent(med, doc.map("o1600"), RUST, L(5) + 0.1, t_out=W(6, "two") + 0.3))
    film.add(Extent(med, doc.map("o1600"), RUST, W(6, "two") + 0.1, alpha=0.22))
    for txt, x, y, w in (("EUROPE", -6500, -1500, "three"), ("ASIA", 9000, -1500, "three"), ("AFRICA", -4000, 6500, "continents")):
        film.add(BigText(txt, x, y, 1500, W(5, w) - 0.1 + (0.3 if txt == "ASIA" else 0), t_out=W(6, "two") + 0.3, rgb=WHITE))
    cam(L(5) + 0.7, 0, 1050, 0.122)
    cam(E(5), 0, 1000, 0.124)

    # 6: Vienna, then decline
    dx, dy = CD
    film.add(Print("P07", dx, dy, 3400, rot=1.2, t_in=L(6) - 0.2, label="BATTLE OF VIENNA · 1683", label_t=W(6, "Vienna")))
    film.add(StringLine(vie, (dx + 1200, dy + 1150), t_in=W(6, "Vienna"), dur=0.6, sag=0.03, width=18))
    film.add(Stamp("DEFEATED", dx + 200, dy + 100, size=340, rot=-7, t_in=W(6, "Vienna") + 0.1))
    film.add(Extent(med, doc.map("o1914"), RUST, W(6, "two") + 0.1))
    film.add(BigText("200 YEARS OF DECLINE", 0, -8600, 900, W(6, "two"), t_out=E(7), rgb=WHITE))
    cam(L(6) + 0.4, dx, dy + 400, 0.62, 0.6)
    cam(W(6, "two") - 0.1, dx + 200, dy + 300, 0.66, 0.4)
    cam(W(6, "two") + 0.8, 0, 300, 0.12, 0.0)
    cam(E(6), 0, 400, 0.122, 0.0)

    # 7: 1922, the last sultan
    ex, ey = CE
    film.add(Print("P09", ex + 2100, ey, 1700, rot=1.4, t_in=L(7) - 0.1, label="MEHMED VI · NOV 17, 1922", label_t=W(7, "last")))
    film.add(BigText("1922", ex - 1200, ey - 200, 900, W(7, "nineteen") - 0.1, bar=HILITE, bar_h=0.92, rgb=DARK, shadow=False))
    film.add(Stamp("EXILED", ex + 2100, ey + 900, size=300, rot=6, t_in=W(7, "sailed") - 0.05))
    film.add(StringLine(con, (ex + 2100, ey - 1300), t_in=W(7, "last"), dur=0.9, sag=0.02, width=18))
    cam(L(7) + 0.4, ex + 600, ey + 200, 0.62, 0.4)
    cam(E(7), ex + 700, ey + 300, 0.65, 0.6)

    # 8: the whole wall
    film.add(BigText("THE OTTOMAN EMPIRE  1299-1922", 0, -15000, 1100, E(8) - 0.4, rgb=WHITE, hit=0.6))
    cam(L(8) + 0.8, 0, 0, 0.07, 0.0)
    cam(E(8), 0, -400, 0.066, 0.0)
    cam(film.duration, 0, -400, 0.064, 0.0)
    cue("whoosh", L(8) + 0.1, 0.5)

    film.fade_in, film.fade_out = 0.5, 1.0
    return film
