"""SIX HUNDRED YEARS: the Ottoman Empire, 1299 to 1922, about 108 s.

One continuous camera over one wall: a map of the Mediterranean world in the middle, on which the
empire's extent grows (c. 1400, c. 1600) and shrinks (1914). The cold open (Constantinople, 1453)
hangs above the map over the city, Osman and Suleiman out on the cork to the east, the 1683 siege
of Vienna above the map to the north-west, and the end of the empire below the map.

Times all come from the voiceover (doc.L / doc.E / doc.W), so a new voice re-times the film by itself.
World units are 4K pixels at zoom 1.
"""
from engine import (HILITE, MUSTARD, RED, RUST, WHITE, BigText, Counter, Film, GeoMap, Item, PenMark, Print,
                    Route, Stamp, StringLine, XMarker, _rings_path, ease_in_out, paint, ramp)

K = 30000
LBL = dict(size=2.6, label_size=150)
BIG = dict(size=5.5, label_size=150)     # markers read on the whole-map shot
LEG = (-10400, 8900)                     # map legend block, bottom left of the sheet
DARK = (30, 26, 22)

CA = (1500, -12700)      # cold open: above the map, over Constantinople
CB = (21000, -3500)      # Osman: east of the map
CC = (21300, 4700)       # Suleiman and Sinan: east of the map, lower
CD = (-9200, -12600)     # Vienna 1683: above the map, over Vienna
CE = (3000, 14100)       # the end: below the map


class Extent(Item):
    """The empire's territory at one date, from historical-basemaps, drawn on the GeoMap's projection.
    Fades in at t_in; can fade to a ghost (to_alpha at t_change) to show land that was lost."""
    z = 1

    def __init__(self, geomap, data, rgb, t_in, alpha=0.82, t_change=None, to_alpha=None, t_out=None):
        super().__init__(t_in, t_out)
        rings = [r for rr in data["regions"].values() for r in rr]
        self.path = _rings_path(rings, geomap.w)
        self.sheet = geomap.sheet().makeInset(70, 70)
        self.rgb, self.alpha, self.t_change, self.to_alpha = rgb, alpha, t_change, to_alpha
        self.box = self.path.getBounds().makeOutset(300, 300)

    def bounds(self, res):
        return self.box

    def draw(self, c, res, t):
        a = self.alpha * ease_in_out(ramp(t, self.t_in, 0.9)) * self.fade(t)
        if self.t_change is not None:
            u = ease_in_out(ramp(t, self.t_change, 1.0))
            a = a + (self.to_alpha - self.alpha) * u * self.fade(t)
        if a <= 0:
            return
        c.save(); c.clipRect(self.sheet)
        c.drawPath(self.path, paint(self.rgb, a))
        c.drawPath(self.path, paint((250, 246, 238), min(1.0, a * 0.9), stroke=10))
        c.restore()


def build_film(doc):
    L, E, W = doc.L, doc.E, doc.W
    film = Film(doc.duration + 4.0, fps=30, look="wall")      # a held tail for the final pull-back
    cue = film.cue

    def cam(t, x, y, z, rot=0.0, r=None, k=0.55):
        # wide shots get a wide, soft light; close shots light about 45% of the frame
        film.shot(t, x, y, z, rot, radius=r or (1500 / z), strength=k if z > 0.3 else 0.18)

    med = film.add(GeoMap(doc.map("med"), K, look="period"))
    con, sog, vie, bel = (med.place(n) for n in ("Constantinople", "Sogut", "Vienna", "Belgrade"))
    basra, algiers, cairo = (med.place(n) for n in ("Basra", "Algiers", "Cairo"))

    # ============================================================ COLD OPEN (1-5)
    ax, ay = CA
    film.add(BigText("MAY 29, 1453", ax, ay - 3000, 560, L(1) - 0.1, t_out=E(4), type_on=0.6, bar=HILITE, bar_h=0.92, rgb=DARK, shadow=False))
    film.add(XMarker(*con, "CONSTANTINOPLE", t_in=W(1, "Constantinople"), t_out=E(9), side="left", **LBL))
    walls = film.add(Print("P01", ax - 3100, ay + 200, 3000, rot=-1.4, t_in=W(1, "walls") - 0.1, label="THE LAND WALLS, BUILT c. 413", label_t=W(1, "thousand")))
    film.add(StringLine(con, (ax - 3100, ay + 1200), t_in=W(1, "walls"), dur=0.8, sag=0.03, width=18, persist=True))
    meh = film.add(Print("P02", ax + 700, ay - 100, 1700, rot=1.6, t_in=L(2) + 0.1, label="MEHMED II · AGE 21", label_t=W(2, "twenty")))
    film.add(Counter(ax + 700, ay + 2650, 640, 70, W(3, "seventy") - 0.1, dur=0.9, caption="SHIPS HAULED OVERLAND, c."))
    zon = film.add(Print("P03", ax + 4000, ay - 100, 1900, rot=-1.2, t_in=L(4) + 0.05, label="PAINTING: FAUSTO ZONARO", label_t=L(4) + 0.6))
    film.add(Stamp("CONQUERED", ax + 4000, ay + 600, size=300, rot=-8, t_in=W(4, "his", nth=0) - 0.1))
    title_t = E(5) + 0.4
    film.add(BigText("THE OTTOMAN EMPIRE", ax + 400, ay - 2950, 820, title_t, rgb=(244, 238, 226), hit=None))
    film.add(PenMark("ellipse", ax + 400, ay - 3230, 8600, 1400, t_in=title_t + 0.35, dur=0.8, width=26, seed=4, rot=-2, rgb=(236, 230, 220)))
    cue("boom", title_t, 0.55)

    cam(0.0, ax, ay - 3200, 1.0, -1.0)
    cam(W(1, "walls") - 0.2, ax - 1000, ay - 2600, 0.8, -0.6)
    cam(W(1, "Constantinople") + 0.5, ax - 700, ay + 3800, 0.26, 0.0)      # pull back: the pin and the walls
    cam(W(1, "thousand"), ax - 3100, ay + 450, 0.78, -0.6)
    cam(L(2) + 0.6, ax + 600, ay + 350, 0.9, 0.4)
    cam(E(2), ax + 700, ay + 450, 0.92, 0.6)
    cam(W(3, "seventy") + 0.2, ax + 700, ay + 2300, 0.95, 0.2)
    cam(E(3), ax + 700, ay + 2450, 0.98, 0.0)
    cam(L(4) + 0.5, ax + 4000, ay + 350, 0.84, -0.4)
    cam(E(4) + 0.2, ax + 4000, ay + 450, 0.86, -0.6)
    cam(L(5) + 0.8, ax + 400, ay - 300, 0.4, 0.0)
    cam(title_t + 1.2, ax + 400, ay - 1300, 0.38, -0.2)

    # ============================================================ OSMAN (6-9)
    bx, by = CB
    film.add(XMarker(*sog, "OSMAN'S LAND", t_in=W(6, "frontier") - 0.1, t_out=E(9), side="right", **LBL))
    film.add(StringLine(sog, (bx - 900, by - 1300), t_in=W(6, "frontier"), dur=1.0, sag=0.02, width=22))
    osman = film.add(Print("P04", bx - 1500, by, 1800, rot=-1.5, t_in=W(6, "chief") - 0.1, label="OSMAN I", label_t=W(6, "Osman")))
    (ox, oy) = doc.on(osman, 0.155, 0.857)
    film.add(PenMark("ellipse", ox, oy, 700, 700, t_in=W(6, "Osman") + 0.05, dur=0.5, width=20, seed=6, rgb=(236, 230, 220)))
    film.add(BigText("OSMANLI", bx + 2300, by - 700, 620, W(7, "Osman-lee") - 0.15, type_on=0.4, rgb=(244, 238, 226)))
    film.add(BigText("OTTOMAN", bx + 2300, by + 500, 620, W(7, "Ottoman") - 0.15, bar=HILITE, bar_h=0.92, rgb=DARK, shadow=False))
    e1400 = film.add(Extent(med, doc.map("o1400"), RUST, W(8, "sixty") - 0.2, t_out=W(12, "height")))
    film.add(BigText("THE EMPIRE, c. 1400", 1200, 700, 360, W(8, "sixty"), t_out=W(12, "height") - 0.3, bar=HILITE, bar_h=0.92, rgb=DARK, shadow=False, grunge=False))
    film.add(PenMark("ellipse", con[0], con[1] + 50, 900, 900, t_in=W(9, "single") - 0.2, dur=0.5, width=22, seed=9, rgb=HILITE))

    cam(L(6) + 0.3, 12000, -2500, 0.24, 0.0)                         # wide: the string runs east off the map
    cam(W(6, "chief") + 0.3, bx - 1500, by + 300, 0.66, -0.4)
    cam(E(6) + 0.2, bx - 1400, by + 500, 0.7, -0.6)
    cam(W(7, "Osman-lee") + 0.2, bx + 1600, by - 300, 0.62, 0.0)
    cam(E(7), bx + 1800, by, 0.65, 0.2)
    cam(W(8, "sixty") + 0.4, 1000, -2000, 0.32, 0.0)                  # the extent fills the map
    cam(E(8), 900, -2100, 0.34, 0.2)
    cam(W(9, "single"), con[0] - 1100, con[1] + 200, 0.48, 0.4)
    cam(E(9) + 0.5, con[0] - 1050, con[1] + 230, 0.5, 0.5)

    # ============================================================ SULEIMAN (10-14)
    cx, cy = CC
    cue("riser", L(10) - 1.2, 0.45, dur=1.1)
    sul = film.add(Print("P05", cx - 1700, cy, 1900, rot=1.3, t_in=W(10, "fifteen") - 0.1, label="SULEIMAN I", label_t=W(10, "Suleiman")))
    film.add(Route(con, vie, t_in=W(11, "Belgrade") - 0.4, dur=1.6, bend=-0.12, width=60))
    film.add(XMarker(*bel, "BELGRADE", t_in=W(11, "Belgrade"), t_out=E(11) + 0.3, side="right", **LBL))
    film.add(XMarker(*vie, "VIENNA", t_in=W(11, "Vienna") - 0.1, t_out=E(17), side="left", **LBL))
    film.add(Extent(med, doc.map("o1600"), RUST, W(12, "height") - 0.3, t_change=L(18) + 0.6, to_alpha=0.22))
    film.add(BigText("THE EMPIRE, c. 1600", *LEG, 900, W(12, "height"), t_out=L(18) + 0.4, bar=HILITE, bar_h=0.92, rgb=DARK, shadow=False, grunge=False))
    film.add(XMarker(*algiers, "ALGIERS", t_in=W(13, "Algiers") - 0.1, t_out=L(15), side="right", **BIG))
    film.add(XMarker(*basra, "BASRA", t_in=W(13, "Persian") - 0.1, t_out=L(15), side="left", **BIG))
    film.add(XMarker(*cairo, "CAIRO", t_in=W(13, "Red") - 0.1, t_out=L(15), side="left", **BIG))
    mosque = film.add(Print("P06", cx + 1700, cy + 100, 2800, rot=-1.0, t_in=W(14, "Sinan") - 0.15, label="SULEYMANIYE MOSQUE · 1557", label_t=W(14, "mosques")))

    cam(L(10) + 0.5, cx - 1700, cy + 300, 0.8, 0.5)
    cam(E(10), cx - 1700, cy + 400, 0.82, 0.8)
    cam(W(11, "Belgrade") + 0.2, -900, -3600, 0.32, 0.0)              # wide: the march on Vienna
    cam(E(11), -1300, -4000, 0.36, -0.2)
    cam(W(12, "height") + 0.5, 0, 1050, 0.122, 0.0, r=20000, k=0.1)                   # the whole map
    cam(E(12), 0, 1000, 0.124, 0.0, r=20000, k=0.1)
    cam(E(13) - 0.1, 0, 1050, 0.126, 0.2, r=20000, k=0.1)
    cam(W(14, "Sinan") + 0.3, cx + 1700, cy + 400, 0.78, -0.4)
    cam(E(14) + 0.5, cx + 1750, cy + 500, 0.8, -0.6)

    # ============================================================ THE TURN (15-19)
    dx, dy = CD
    cue("riser", L(15) - 1.3, 0.5, dur=1.2)
    film.add(Route(con, vie, t_in=L(15) + 0.5, dur=1.4, bend=0.1, width=60, rgb=(236, 120, 96)))
    battle = film.add(Print("P07", dx, dy, 3400, rot=1.2, t_in=W(16, "relief") - 0.15, label="BATTLE OF VIENNA · SEPT 12, 1683", label_t=W(16, "Poland")))
    film.add(StringLine(vie, (dx + 1200, dy + 1150), t_in=W(16, "relief"), dur=0.8, sag=0.03, width=18))
    film.add(Stamp("DEFEATED", dx + 200, dy + 100, size=340, rot=-7, t_in=W(17, "single") - 0.1))
    e1914 = film.add(Extent(med, doc.map("o1914"), RUST, L(18) + 0.7, alpha=0.9))
    film.add(BigText("THE EMPIRE, 1914", *LEG, 900, L(18) + 1.0, t_out=E(20), bar=HILITE, bar_h=0.92, rgb=DARK, shadow=False, grunge=False))
    ex, ey = CE
    cartoon = film.add(Print("P08", ex - 4300, ey, 2600, rot=-1.6, paper=True, t_in=W(19, "tsar") - 0.1, label="CARTOON, 1898", label_t=W(19, "sick")))
    for k in range(3):
        cue("heartbeat", L(17) + 0.1 + k * 0.6, 0.5)

    cam(L(15) + 0.6, -1200, -4200, 0.3, 0.2)
    cam(E(15) - 0.2, -2500, -5300, 0.36, 0.0, r=6000, k=0.25)
    cam(W(16, "relief") + 0.3, dx, dy + 350, 0.72, 0.6)
    cam(E(16), dx + 100, dy + 450, 0.75, 0.8)
    cam(W(17, "single"), dx + 200, dy + 100, 0.95, 0.6)
    cam(E(17) + 0.2, dx + 220, dy + 120, 0.98, 0.4)
    cam(L(18) + 0.9, 0, 1050, 0.122, 0.0, r=20000, k=0.1)                              # the empire shrinks
    cam(E(18), 200, 1050, 0.124, 0.0, r=20000, k=0.1)
    cam(W(19, "tsar") + 0.4, ex - 4300, ey + 300, 0.8, -0.6)
    cam(E(19) + 0.4, ex - 4250, ey + 400, 0.82, -0.8)

    # ============================================================ THE END (20-23)
    film.add(BigText("1914", ex - 1000, ey - 300, 900, W(20, "nineteen") - 0.1, rgb=(244, 238, 226), hit=0.6))
    film.add(Stamp("LOST", ex - 1000, ey + 500, size=330, rot=6, t_in=W(20, "lost") - 0.1))
    mvi = film.add(Print("P09", ex + 2100, ey, 1700, rot=1.4, t_in=W(21, "last") - 0.15, label="MEHMED VI · NOV 17, 1922", label_t=W(21, "sultan")))
    film.add(Counter(ex + 5600, ey - 200, 900, 623, W(22, "Six") - 0.1, dur=1.4, caption="YEARS · 1299 TO 1922"))
    film.add(PenMark("ellipse", ax + 700, ay + 2500, 2600, 1100, t_in=W(23, "ships") - 0.2, dur=0.6, width=24, seed=21, rot=-2, rgb=HILITE))
    film.add(PenMark("ellipse", ex + 2100, ey + 300, 2600, 3200, t_in=W(23, "sailing") - 0.2, dur=0.6, width=24, seed=22, rot=2, rgb=HILITE))

    cam(L(20) + 0.5, ex - 1000, ey, 0.8, 0.0)
    cam(E(20), ex - 900, ey + 100, 0.85, 0.2)
    cam(W(21, "last") + 0.3, ex + 2100, ey + 400, 0.8, 0.6)
    cam(E(21), ex + 2150, ey + 500, 0.82, 0.8)
    cam(W(22, "Six") + 0.4, ex + 5600, ey - 300, 0.85, 0.0)
    cam(E(22), ex + 5500, ey - 300, 0.9, -0.2)
    cam(W(23, "ships") + 0.1, ax + 1500, ay + 1500, 0.3, 0.0)          # back up to the cold open
    cam(W(23, "sailing") + 0.2, ex + 1500, ey - 200, 0.3, 0.0)        # down to the last sultan
    cam(E(23) + 0.4, ex + 1600, ey - 400, 0.27, 0.0)
    cam(E(23) + 2.4, 6600, -300, 0.074, 0.0, r=30000, k=0.08)
    cam(film.duration, 6800, -300, 0.063, 0.0, r=30000, k=0.06)                         # the whole wall

    film.fade_in, film.fade_out = 0.9, 2.2
    return film
