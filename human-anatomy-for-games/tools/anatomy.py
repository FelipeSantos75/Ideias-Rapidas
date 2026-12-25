"""Chapter 03 on the mannequin: surface muscles and bony landmarks, painted on the volumes.

Each muscle is an outline on its volume: (place along it, angle). 0 = front, + = toward the outer side of the body,
180 = back. On limbs the place runs from 0 at the upper joint to 1 at the lower one. On the torso it is the row number
of the profile in mannequin.py (4 = waist, 6 = chest line, 9 = base of the neck).
Shapes are simplified drawings of attachments and borders described in docs/03; they are not measurements.
"""
import math

import numpy as np
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

PUSH, PULL, CORE, HIP, FRONT, BACK, LOW = ((.93, .60, .52), (.55, .72, .90), (.96, .82, .55), (.80, .66, .88), (.95, .70, .45), (.56, .80, .68), (.62, .76, .60))
BONE = (.97, .95, .88)
LINE = (.36, .30, .32)

TORSO = {
    "Trapezius": (PULL, [(9.7, 158), (9.0, 135), (8.5, 100), (7.9, 122), (7.0, 155), (5.3, 178.5), (9.7, 178.5)]),
    "Latissimus dorsi": (BACK, [(6.9, 98), (6.0, 97), (4.8, 112), (3.7, 138), (3.3, 178), (5.2, 178), (6.3, 158), (7.0, 128)]),
    "Pectoralis major": (PUSH, [(8.8, 5), (7.5, 4), (6.25, 7), (6.0, 26), (6.1, 48), (6.6, 68), (7.4, 84), (8.1, 72), (8.7, 42)]),
    "Rectus abdominis": (CORE, [(5.95, 3), (5.9, 22), (5.2, 27), (4, 27), (2.6, 24), (1.1, 8), (1.1, 3)]),
    "External oblique": (BACK, [(5.6, 32), (5.7, 60), (5.2, 88), (4.2, 104), (3.3, 100), (2.9, 62), (3.2, 34), (4.4, 31)]),
    "Serratus anterior": (PULL, [(6.5, 78), (6.4, 96), (5.7, 96), (5.6, 86), (5.9, 72)]),
    "Gluteus medius": (HIP, [(3.6, 82), (3.5, 125), (2.9, 140), (2.3, 108), (2.2, 86)]),
    "Gluteus maximus": (HIP, [(3.1, 176), (3.0, 146), (2.3, 112), (1.5, 108), (.9, 130), (.7, 172)]),
}
UPPER_ARM = {
    "Deltoid": (PUSH, [(-.19, -75), (-.04, -48), (.18, 10), (.36, 62), (.52, 92), (.36, 126), (.16, 172), (-.02, 214), (-.19, 240)]),
    "Biceps": (FRONT, [(.16, -18), (.36, -50), (.66, -48), (.93, -4), (.68, 36), (.42, 36), (.24, 8)]),
    "Brachialis": (LOW, [(.52, 78), (.60, 46), (.80, 34), (.95, 30), (.84, 74), (.66, 92)]),
    "Triceps": (PULL, [(.28, 176), (.34, 142), (.50, 112), (.72, 112), (.80, 140), (.62, 172), (.80, 205), (.72, 240), (.45, 250), (.22, 222)]),
}
FOREARM = {
    "Brachioradialis": (FRONT, [(-.02, 48), (.18, 26), (.45, 14), (.66, 24), (.42, 48), (.15, 72)]),
    "Forearm flexors": (BACK, [(.05, -28), (.25, 10), (.5, 4), (.72, -12), (.62, -70), (.38, -112), (.10, -112)]),
    "Forearm extensors": (PULL, [(.02, 88), (.22, 64), (.50, 56), (.74, 78), (.60, 132), (.34, 172), (.08, 158)]),
}
THIGH = {
    "Adductors": (HIP, [(-.03, -30), (.20, -42), (.52, -66), (.42, -108), (.12, -126), (-.03, -100)]),
    "Hamstrings": (BACK, [(.14, 128), (.30, 112), (.62, 112), (.93, 116), (.80, 150), (.70, 180), (.80, 212), (.93, 244), (.60, 240), (.28, 232), (.12, 190)]),
    "Vastus lateralis": (FRONT, [(.12, 60), (.28, 26), (.60, 20), (.80, 24), (.86, 44), (.70, 76), (.35, 88)]),
    "Vastus medialis": (FRONT, [(.46, -30), (.62, -19), (.82, -18), (.94, -30), (.93, -58), (.78, -70), (.60, -54)]),
    "Rectus femoris": (PUSH, [(.03, 16), (.14, 24), (.42, 22), (.72, 15), (.86, 6), (.86, -8), (.70, -16), (.42, -20), (.16, -8)]),
    "Sartorius": (LOW, [(-.04, 34), (.04, 26), (.28, -14), (.50, -40), (.72, -68), (.98, -98), (.98, -110), (.70, -82), (.48, -52), (.26, -26), (.02, 12)]),
}
SHANK = {
    "Soleus": (LOW, [(.22, 74), (.40, 80), (.62, 104), (.80, 150), (.80, 210), (.62, 256), (.42, 272), (.34, 262), (.52, 200), (.46, 150), (.28, 100)]),
    "Gastrocnemius": (BACK, [(.03, 176), (.06, 130), (.20, 102), (.36, 110), (.44, 146), (.43, 178), (.52, 206), (.50, 240), (.32, 262), (.16, 252), (.05, 224)]),
    "Tibialis anterior": (PULL, [(.08, 26), (.20, 44), (.40, 42), (.66, 22), (.86, -8), (.66, 4), (.36, 5), (.14, 6)]),
}
SETS = {"torso": TORSO, "uarm": UPPER_ARM, "farm": FOREARM, "thigh": THIGH, "shank": SHANK}


def _round(pts, times=3):
    """Closed outline with its corners cut (Chaikin)."""
    p = np.array(pts, float)
    for _ in range(times):
        q = np.roll(p, -1, 0)
        p = np.stack([p * .75 + q * .25, p * .25 + q * .75], 1).reshape(-1, 2)
    return p


def _facing(view, loft, t, sign):
    """Angles (from, to) of the half of this section that faces the viewer."""
    c, x, z, w, d, _ = loft.rings[int(round(loft.u(t)))]
    top = math.degrees(math.atan2(view.depth(x) * sign * w, view.depth(z) * d))
    return top - 89, top + 89


def area(view, loft, outline, sign):
    """Visible part of a muscle on screen: its outline cut by the edge of the volume, then projected."""
    K = 100.0                                                   # puts both scales in similar units
    shape = Polygon([(t * K, a) for t, a in _round(outline)]).buffer(0)
    t0, _, t1, _ = shape.bounds
    T = np.linspace(t0 - 1, t1 + 1, 36)
    E = np.array([_facing(view, loft, t / K, sign) for t in T])
    for i in range(1, len(E)):                                  # keep the edge continuous
        E[i] -= 360 * round((E[i, 0] - E[i - 1, 0]) / 360)
    out = []
    for k in (-720, -360, 0, 360, 720):
        side = Polygon([*zip(T, E[:, 0] + k), *zip(T[::-1], E[::-1, 1] + k)]).buffer(0)
        cut = shape.intersection(side)
        for g in getattr(cut, "geoms", [cut]):
            if g.geom_type != "Polygon" or g.area < 4:
                continue
            ring = g.exterior.segmentize(3.0).coords
            xy = [view(loft.at(loft.u(t / K), math.radians(a) * sign)[0])[0][0] for t, a in ring]
            out.append(Polygon(xy).buffer(0))
    return unary_union(out)


class Painter:
    def __init__(self, tint=1.0):
        self.tint, self.found = tint, {}

    def _set(self, pen, loft, kind, sign, side):
        for name, (col, outline) in SETS[kind].items():
            g = area(pen.v, loft, outline, sign)
            if g.is_empty or g.area < (pen.v.s * .012) ** 2:
                continue
            c = tuple(1 - (1 - q) * self.tint for q in col)
            pen.shape(g, c, 1.1, LINE)
            big = max(getattr(g, "geoms", [g]), key=lambda q: q.area)
            if big.area > self.found.get((name, side), (0,))[0]:
                q = big.representative_point()
                self.found[name, side] = (big.area, q.x, q.y)

    def torso(self, pen, f):
        t = f.torso
        for s, x in (("L", 1), ("R", -1)):
            self._set(pen, t, "torso", x, s)
        for row in (4.35, 4.95, 5.5):                                    # tendon lines of the abdomen
            pen.surface(t, [(t.u(row), a) for a in np.linspace(-.42, .42, 20)], LINE, 1.1)
        for s, x in (("L", 1), ("R", -1)):
            a = f.b.arm[s]                                               # collarbone, following the shoulder
            tip = a["shoulder"] + f.b.Rc @ np.array([-.004 * x, .030, .004])
            mid = (a["notch"] + tip) / 2 + f.b.Rc @ np.array([0, .004, .016])
            if pen.v.depth(f.b.Rc[:, 2]) > -.15:
                pen.line(_bez(a["notch"], mid, tip), (.30, .28, .26), 5.2)
                pen.line(_bez(a["notch"], mid, tip), BONE, 3.0)
            else:                                                        # spine of the shoulder blade
                inn = f.b.N + f.b.Rc @ np.array([.040 * x, -.052, -.052])
                pen.line([inn, tip + f.b.Rc @ np.array([0, -.004, -.026])], (.30, .28, .26), 4.6)
                pen.line([inn, tip + f.b.Rc @ np.array([0, -.004, -.026])], BONE, 2.4)

    def limb(self, pen, f, kind, s):
        x = 1 if s == "L" else -1
        L = f.parts[kind + s]
        self._set(pen, L, kind, x, s)
        spots = {"shank": [(.955, -78, .0085), (1.0, 98, .0085)], "uarm": [(1.0, 180, .010)], "farm": [(.95, -150, .007)]}.get(kind, [])
        for t, a, r in spots:                                            # ankle bones, elbow, wrist
            p, c = L.at(L.u(t), math.radians(a) * x)
            if pen.v.depth(p - c) > .004:
                self._spot(pen, p, r)
        if kind == "shank":                                              # kneecap and the bare shin
            g = f.b.leg[s]
            pen.surface(L, [(L.u(t), math.radians(-7) * x) for t in np.linspace(.10, .62, 24)], (.55, .50, .46), 1.6)

    def kneecap(self, pen, f, s):
        g = f.b.leg[s]
        if pen.v.depth(g["front"]) > .12:
            self._spot(pen, g["knee"] + g["front"] * .032, .017)

    @staticmethod
    def _spot(pen, p, r):
        (x, y), = pen.v(p)[0]
        pen.shape(Point(x, y).buffer(r * pen.v.s), BONE, 1.3, LINE)


def _bez(a, b, c):
    return [a * (1 - t) ** 2 + 2 * b * t * (1 - t) + c * t * t for t in np.linspace(0, 1, 16)]
