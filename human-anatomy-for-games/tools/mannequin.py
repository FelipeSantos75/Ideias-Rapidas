"""Construction mannequin: a 3D body of simple volumes, drawn as line art in any pose and from any angle.

Axes: x = the figure's left, y = up, z = the figure's front. Lengths are fractions of standing height.
Bone lengths follow docs/11-pose-standard.md; the widths of the volumes are drawing choices.
Build order: gesture and tilt lines, chest and pelvis masses, joints, volumes.
"""
import math

import cairocffi as cairo
import numpy as np
from shapely.affinity import translate
from shapely.geometry import LineString, MultiPoint
from shapely.ops import unary_union

UPPER_ARM, FOREARM, THIGH, SHANK = .160, .153, .227, .249
WAIST_UP, CHEST_UP, ANKLE_UP = .095, .210, .039
HIP_X, SHOULDER_X, SHOULDER_DROP = .052, .104, .028
INK, SOFT, GUIDE = (.10, .10, .12), (.52, .55, .60), (.13, .42, .80)
V = lambda *a: np.array(a, float)


def unit(v):
    return v / (np.linalg.norm(v) or 1)


def rot(yaw=0, pitch=0, roll=0):
    """yaw turns to the figure's left, pitch bends forward, roll drops the figure's left side."""
    y, p, r = (math.radians(a) for a in (yaw, pitch, -roll))
    Y = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]])
    P = np.array([[1, 0, 0], [0, math.cos(p), -math.sin(p)], [0, math.sin(p), math.cos(p)]])
    R = np.array([[math.cos(r), -math.sin(r), 0], [math.sin(r), math.cos(r), 0], [0, 0, 1]])
    return Y @ P @ R


def two_bone(a, target, l1, l2, pole):
    """Middle joint of a two-bone limb reaching for target, bending toward pole. Returns (middle, end)."""
    d = target - a
    n = min(np.linalg.norm(d), (l1 + l2) * .999)
    d = unit(d)
    k = (l1 * l1 - l2 * l2 + n * n) / (2 * n)
    side = unit(pole - d * (pole @ d))
    return a + d * k + side * math.sqrt(max(l1 * l1 - k * k, 0)), a + d * n


class Body:
    """pelvis, chest, head: rotation matrices. hands / feet: per side 'L','R'. See poses.py for examples."""

    def __init__(self, pelvis_at, pelvis, chest, head, legs, arms):
        self.P, self.Rp, self.Rc, self.Rh = V(*pelvis_at), pelvis, chest, head
        self.W = self.P + pelvis @ V(0, WAIST_UP, .004)
        self.N = self.W + chest @ V(0, CHEST_UP, -.006)
        self.H = self.N + unit(chest @ V(0, 1, .12) + head @ V(0, 1, .12)) * .052 + head @ V(0, .058, .012)
        self.leg, self.arm, self.face = {}, {}, None
        for s, x in (("L", 1), ("R", -1)):
            hip = self.P + pelvis @ V(HIP_X * x, 0, 0)
            g = legs[s]
            if "ankle" in g:
                knee, ankle = two_bone(hip, V(*g["ankle"]), THIGH, SHANK, V(*g["pole"]))
            else:
                knee = hip + unit(V(*g["thigh"])) * THIGH
                ankle = knee + unit(V(*g["shank"])) * SHANK
            self.leg[s] = dict(hip=hip, knee=knee, ankle=ankle, foot=g["foot"], toe=g.get("toe"))
            sh = self.N + chest @ (V(SHOULDER_X * x, -SHOULDER_DROP, 0) + V(*arms[s].get("shrug", (0, 0, 0))))
            a = arms[s]
            notch = self.N + chest @ V(.012 * x, -.012, .022)                  # inner end of the collarbone
            rest, lift = sh, 0.0
            for _ in range(6):
                if "wrist" in a:
                    elbow, wrist = two_bone(sh, V(*a["wrist"]), UPPER_ARM, FOREARM, V(*a["pole"]))
                else:
                    elbow = sh + unit(V(*a["upper"])) * UPPER_ARM
                    wrist = elbow + unit(V(*a["fore"])) * FOREARM
                up = math.degrees(math.acos(np.clip(unit(elbow - sh) @ -chest[:, 1], -1, 1)))
                lift = max(0.0, up - 30) * .2
                q = math.radians(lift) * x
                L = chest.T @ (rest - notch)
                sh = notch + chest @ V(L[0] * math.cos(q) - L[1] * math.sin(q), L[0] * math.sin(q) + L[1] * math.cos(q), L[2])
            self.arm[s] = dict(shoulder=sh, elbow=elbow, wrist=wrist, palm=V(*a.get("palm", (0, 0, 1))),
                               notch=notch, raised=up, clavicle=lift, curl=a.get("curl"), wrist_up=a.get("wrist_up", 0))


class View:
    """Orthographic camera. yaw 0 = front, 90 = the figure faces screen right, 180 = back."""

    def __init__(self, yaw, pitch, scale, cx, ground):
        y, p = math.radians(yaw), math.radians(pitch)
        A = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]])
        B = np.array([[1, 0, 0], [0, math.cos(p), -math.sin(p)], [0, math.sin(p), math.cos(p)]])
        self.M, self.s, self.cx, self.g = B @ A, scale, cx, ground

    def __call__(self, pts):
        q = np.atleast_2d(pts) @ self.M.T
        return np.c_[self.cx + q[:, 0] * self.s, self.g - q[:, 1] * self.s], q[:, 2]

    def depth(self, p):
        return (self.M @ p)[2]


def smooth(keys, n):
    """Catmull-Rom through rows of numbers."""
    k = np.array(keys, float)
    k = np.vstack([2 * k[0] - k[1], k, 2 * k[-1] - k[-2]])
    out = []
    for i in range(1, len(k) - 2):
        a, b, c, d = k[i - 1:i + 3]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [k[-2]])


class Loft:
    """Rings (centre, side axis, front axis, half width, half depth, squareness)."""

    def __init__(self, rings, ts=None):
        self.rings, self.ts = rings, ts if ts is not None else list(range(len(rings)))

    def u(self, t):
        """Ring position for a place t on the volume's own scale."""
        a = np.array(self.ts, float)
        return float(np.interp(t, a, np.arange(len(a)))) if a[-1] > a[0] else float(np.interp(-t, -a, np.arange(len(a))))

    def point(self, i, a):
        c, x, z, w, d, q = self.rings[i]
        e = 2 / q
        ca, sa = math.cos(a), math.sin(a)
        return c + x * w * math.copysign(abs(sa) ** e, sa) + z * d * math.copysign(abs(ca) ** e, ca)

    def at(self, u, a):
        """Point at a fractional ring position, with the centre of that section."""
        u = min(max(u, 0), len(self.rings) - 1.001)
        i, t = int(u), u - int(u)
        return (self.point(i, a) * (1 - t) + self.point(i + 1, a) * t,
                self.rings[i][0] * (1 - t) + self.rings[i + 1][0] * t)

    def ring(self, i, n=48):
        return np.array([self.point(i, 2 * math.pi * k / n) for k in range(n + 1)])

    def outline(self, view):
        P = [view(self.ring(i))[0] for i in range(len(self.rings))]
        return unary_union([MultiPoint(np.vstack(p)).convex_hull for p in zip(P, P[1:])])


def limb(a, b, front, prof, out=0):
    """prof rows: t along the bone, half width, half depth, shift to the front."""
    ax = unit(b - a)
    z = unit(front - ax * (front @ ax))
    x = np.cross(-ax, z)
    L = np.linalg.norm(b - a)
    rings = []
    rows = smooth([(*p, 0)[:5] if len(p) == 4 else p for p in prof], 7)
    for t, w, d, f, o in rows:                              # o shifts the section to the outer side
        rings.append((a + ax * L * t + z * f + x * o * out, x, z, max(w, .001), max(d, .001), 2.0))
    return Loft(rings, [q[0] for q in rows])


THIGH_P = [(-.20, .006, .007, 0, .002), (-.16, .032, .034, 0, .002), (-.07, .050, .054, 0, .003), (.12, .057, .062, .002, .003), (.45, .048, .055, .007, .003), (.80, .036, .039, .004, -.003), (.97, .032, .035, .002, -.001), (1.07, .025, .027, 0, 0), (1.12, .006, .007, 0, 0)]
SHANK_P = [(-.12, .006, .007, 0, 0), (-.08, .022, .025, 0, 0), (.03, .031, .034, .002, 0), (.22, .038, .041, -.009, .002), (.36, .037, .040, -.011, -.002), (.55, .029, .033, -.007, -.002), (.80, .019, .023, -.001, 0), (.97, .019, .022, 0, 0), (1.05, .015, .017, 0, 0), (1.09, .004, .005, 0, 0)]
UARM_P = [(-.24, .005, .005, 0), (-.18, .024, .024, 0), (-.06, .036, .036, 0), (.15, .038, .038, 0), (.50, .029, .034, .002), (.85, .024, .026, 0), (1.0, .024, .025, 0), (1.09, .017, .018, 0), (1.14, .005, .005, 0)]
FARM_P = [(-.15, .005, .005, 0), (-.10, .017, .018, 0), (.05, .025, .025, 0), (.25, .029, .027, 0), (.65, .021, .019, 0), (.95, .016, .013, 0), (1.03, .013, .011, 0)]


def swell(prof, at, amount):
    """Thicken a limb around one place, toward its front (+) or its back (-)."""
    out = []
    for row in prof:
        k = math.exp(-((row[0] - at) / .20) ** 2) * amount
        out.append((row[0], row[1] + abs(k) * .35, row[2] + abs(k) * .5, row[3] + k * .5, *row[4:]))
    return out


class Figure:
    def __init__(self, body):
        self.b = b = body
        pel, che = b.Rp, b.Rc
        # torso: y above its own base, half width, half depth, front shift, squareness
        lo = [(-.060, .018, .030, .000, 2.0), (-.040, .046, .052, .000, 2.2), (-.005, .084, .066, -.004, 2.4), (.035, .086, .062, -.002, 2.5)]
        mid = [(WAIST_UP, .073, .053, .002, 2.4)]
        hi = [(.055, .077, .059, .004, 2.5), (.105, .090, .068, .006, 2.7), (.150, .094, .065, .003, 2.8), (.183, .080, .048, -.004, 2.5), (.206, .044, .034, -.006, 2.1), (.214, .028, .028, -.006, 2)]
        rows = []
        for y, w, d, f, q in lo:
            rows.append([*(b.P + pel @ V(0, y, f)), *pel[:, 0], *pel[:, 2], w, d, q])
        part = lambda k: (unit(pel[:, 0] * (1 - k) + che[:, 0] * k), unit(pel[:, 2] * (1 - k) + che[:, 2] * k))
        for y, w, d, f, q in mid:
            x, z = part(.22)
            rows.append([*(b.W + z * f), *x, *z, w, d, q])
        for (y, w, d, f, q), k in zip(hi, (.45, .75, 1, 1, 1, 1)):
            x, z = part(k)
            rows.append([*(b.W + che @ V(0, y, 0) + z * f), *x, *z, w, d, q])
        self.n = 8
        s = smooth(rows, self.n)
        self.torso = Loft([(r[:3], unit(r[3:6]), unit(r[6:9]), r[9], r[10], r[11]) for r in s], [i / self.n for i in range(len(s))])
        neck_top = b.H + b.Rh @ V(0, -.030, -.016)
        self.neck = limb(b.N + che @ V(0, -.012, -.004), neck_top, che[:, 2], [(-.02, .056, .036, -.004), (.12, .043, .034, -.003), (.32, .031, .031, 0), (.7, .027, .029, 0), (1.1, .026, .028, 0)])
        # head: skull above, jaw narrowing to the chin; y from the centre of the head
        prof = [(.066, .004, .006, -.006), (.060, .025, .031, -.007), (.040, .042, .051, -.009), (.012, .047, .057, -.009), (-.012, .045, .053, -.005), (-.034, .039, .044, .003), (-.052, .029, .031, .013), (-.062, .018, .019, .021), (-.066, .008, .010, .024)]
        self.head = Loft([(b.H + b.Rh @ V(0, r[0], r[3]), b.Rh[:, 0], b.Rh[:, 2], max(r[1], .002), max(r[2], .002), 2.1) for r in smooth(prof, 6)], [r[0] for r in smooth(prof, 6)])
        self.parts = {}
        bend = lambda a, m, e: math.degrees(math.acos(np.clip(unit(m - a) @ unit(e - m), -1, 1)))
        for s in "LR":
            g = b.leg[s]
            fk = self._front(g["hip"], g["knee"], g["ankle"], pel[:, 2])
            sole = g["foot"][:, 2] @ unit(g["knee"] - g["ankle"])             # 0 = right angle, minus = toes down
            down = min(max(-math.asin(np.clip(sole, -1, 1)) / math.radians(45), 0), 1.2)
            self.parts["thigh" + s] = limb(g["hip"], g["knee"], fk, swell(THIGH_P, .60, -.006 * min(bend(g["hip"], g["knee"], g["ankle"]) / 90, 1.2)), 1 if s == "L" else -1)
            self.parts["shank" + s] = limb(g["knee"], g["ankle"], fk, swell(SHANK_P, .26, -.008 * down), 1 if s == "L" else -1)
            g["front"] = fk
            a = b.arm[s]
            fa = a["front"] = self._front(a["shoulder"], a["elbow"], a["wrist"], che[:, 2], -1)
            self.parts["uarm" + s] = limb(a["shoulder"], a["elbow"], fa, swell(UARM_P, .52, .008 * bend(a["shoulder"], a["elbow"], a["wrist"]) / 140))
            self.parts["farm" + s] = limb(a["elbow"], a["wrist"], fa, FARM_P)

    @staticmethod
    def _front(a, m, e, default, sign=1):
        ax = unit(e - a)
        out = (m - a) - ax * ((m - a) @ ax)
        return unit(out) * sign if np.linalg.norm(out) > .012 else default

    def fist(self, s):
        a = self.b.arm[s]
        d = unit(a["wrist"] - a["elbow"])
        n = unit(a["palm"] - d * (a["palm"] @ d))       # palm normal
        x = np.cross(d, n)
        c = a["wrist"]
        sec = lambda t, w, h, o=0: [c + d * t + x * w * i + n * (h * j + o) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        return dict(blocks=[sec(-.004, .014, .011) + sec(.018, .021, .015), sec(.018, .021, .015) + sec(.050, .023, .019, .004), sec(.050, .023, .019, .004) + sec(.060, .019, .014, .006)],
                    lines=[np.array(sec(.018, .021, .015) + sec(.018, .021, .015)[:1]), np.array([c + d * .050 + x * .023 * i - n * .015 for i in (-1, 1)])], at=c + d * .03)

    def hand(self, s):
        """Hand with fingers. curl 0 = open, 1 = fist. Returns chains of points with a radius, back to front of the bones."""
        a = self.b.arm[s]
        d = unit(a["wrist"] - a["elbow"])
        n = unit(a["palm"] - d * (a["palm"] @ d))
        q = math.radians(a["wrist_up"])
        d, n = d * math.cos(q) - n * math.sin(q), n * math.cos(q) + d * math.sin(q)     # wrist bends toward its back
        x = np.cross(d, n) * (1 if s == "R" else -1)                                    # toward the thumb
        c, k = a["wrist"], a["curl"]
        palm = [c + d * t + x * w + n * h for t, w, h in ((0, .012, .006), (0, -.012, .006), (0, .012, -.007), (0, -.012, -.007),
                (.020, .021, .008), (.050, .020, .007), (.048, -.020, .007), (.018, -.018, .008),
                (.020, .021, -.007), (.050, .020, -.008), (.048, -.020, -.008), (.018, -.018, -.007))]
        out = []
        for i, L in enumerate((.041, .046, .042, .033)):                                # first finger to little finger
            off = 1.5 - i
            p = [c + d * (.050 - .002 * abs(off - .5)) + x * off * .0108]
            ang, side = 0, off * 5 * (1 - k)
            for part, full in zip((.46, .30, .24), (82, 98, 62)):
                ang += 7 + full * k
                w = math.radians(ang)
                f = d * math.cos(w) + n * math.sin(w) + x * math.tan(math.radians(side)) * math.cos(w)
                p.append(p[-1] + unit(f) * L * part)
            out.append((p, .0056))
        t0 = c + d * .014 + x * .016 + n * .003
        f1 = unit(x * (.80 - .55 * k) + d * .75 + n * (.15 + .55 * k))
        f2 = unit(x * (.45 - 1.1 * k) + d * .85 + n * (.12 + .5 * k))
        out.append(([t0, t0 + f1 * .026, t0 + f1 * .026 + f2 * .022], .0066))
        knuckle = [c + d * (.050 - .002 * abs(1 - i)) + x * (1.5 - i) * .0108 - n * .0035 for i in range(4)]
        groove = [[c + d * t + x * g * .0108 - n * .0085 for t in (.054, .036)] for g in (1, 0, -1)]
        return dict(palm=palm, fingers=out, at=c + d * .04, knuckle=knuckle, groove=groove, back=-n)

    def foot(self, s):
        g = self.b.leg[s]
        F = g["foot"]                                     # rotation matrix of the foot
        A = g["ankle"]
        p = lambda x, y, z: A + F @ V(x, y - ANKLE_UP, z)
        T = g.get("toe") if g.get("toe") is not None else F
        q = lambda x, y, z: p(0, 0, .074) + T @ V(x, y, z - .074)
        heel = [p(i * .019, 0, -.036) for i in (-1, 1)] + [p(i * .014, .030, -.034) for i in (-1, 1)]
        ank = [p(i * .020, .048, -.018) for i in (-1, 1)] + [p(i * .018, .050, .016) for i in (-1, 1)]
        arch = [p(i * .025, 0, .030) for i in (-1, 1)] + [p(i * .017, .036, .036) for i in (-1, 1)]
        ball = [p(i * .032, 0, .074) for i in (-1, 1)] + [p(i * .025, .019, .072) for i in (-1, 1)]
        toe = [q(i * .024, 0, .108) for i in (-1, 1)] + [q(i * .021, .011, .106) for i in (-1, 1)]
        seg = [heel + ank, ank + arch + [heel[0], heel[1]], arch + ball, ball + toe]
        return dict(blocks=seg, lines=[np.array([ball[0], ball[2], ball[3], ball[1]])], at=p(0, .01, .04))


class Pen:
    def __init__(self, ctx, view, w=1.0, tones=None):
        self.c, self.v, self.w = ctx, view, w
        self.tones, self.tone = tones, None                 # tones: {"near": (light, shade), "far": (light, shade)}
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)

    def path(self, xy, close=False):
        self.c.new_path()
        for i, (x, y) in enumerate(xy):
            (self.c.line_to if i else self.c.move_to)(x, y)
        if close:
            self.c.close_path()

    def line(self, pts, col=INK, w=2.2, dash=None):
        self.path(self.v(np.array(pts))[0])
        self.c.set_dash(dash or [])
        self.c.set_source_rgb(*col)
        self.c.set_line_width(w * self.w)
        self.c.stroke()
        self.c.set_dash([])

    def shape(self, geom, fill=(1, 1, 1), w=2.6, col=INK):
        light, shade = self.tones[self.tone] if self.tones and self.tone and fill == (1, 1, 1) else (fill, None)
        for g in getattr(geom, "geoms", [geom]):
            if shade:
                k = self.v.s
                self._fill(g, shade)
                self._fill(g.intersection(translate(g, .010 * k, -.013 * k)), light)
            else:
                self._fill(g, light)
            self.path(list(g.exterior.coords), True)
            self.c.set_source_rgb(*col)
            self.c.set_line_width(w * self.w)
            self.c.stroke()

    def _fill(self, geom, col):
        self.c.set_source_rgb(*col)
        for g in getattr(geom, "geoms", [geom]):
            if g.geom_type == "Polygon" and not g.is_empty:
                self.path(list(g.exterior.coords), True)
                self.c.fill()

    def ring(self, loft, i, col=SOFT, w=1.5, back=True):
        """Section of a volume: the side facing us solid, the hidden side dashed."""
        P = loft.ring(i)
        c = loft.rings[i][0]
        vis = [self.v.depth(p - c) >= 0 for p in P]
        run, state = [P[0]], vis[0]
        for p, s in zip(P[1:], vis[1:]):
            run.append(p)
            if s != state:
                self._run(run, state, col, w, back)
                run, state = [p], s
        self._run(run, state, col, w, back)

    def _run(self, run, vis, col, w, back):
        if vis:
            self.line(run, col, w)
        elif back:
            self.line(run, col, w * .8, [3 * self.w, 4 * self.w])

    def surface(self, loft, uv, col=SOFT, w=1.6):
        """Curve on a volume given as (ring index, angle); only the part facing us is drawn."""
        run = []
        for i, a in uv:
            p, c = loft.at(i, a)
            if self.v.depth(p - c) > .004:
                run.append(p)
            else:
                if len(run) > 1:
                    self.line(run, col, w)
                run = []
        if len(run) > 1:
            self.line(run, col, w)

    def dot(self, p, r=.013, col=INK, w=2.0):
        (x, y), = self.v(p)[0]
        self.c.new_path()
        self.c.arc(x, y, r * self.v.s, 0, 7)
        self.c.set_source_rgb(1, 1, 1)
        self.c.fill_preserve()
        self.c.set_source_rgb(*col)
        self.c.set_line_width(w * self.w)
        self.c.stroke()


def block(pen, part, w=2.6):
    v = pen.v
    pen.shape(unary_union([MultiPoint(v(np.array(b))[0]).convex_hull for b in part["blocks"]]), w=w)


def draw_hand(pen, h):
    v, k = pen.v, pen.v.s
    back = MultiPoint(v(np.array(h["palm"]))[0]).convex_hull.buffer(.003 * k)
    bumps = [MultiPoint(v(p)[0]).buffer(.0072 * k) for p in h["knuckle"]]
    jobs = [(v.depth(np.mean(h["palm"], 0)), unary_union([back] + bumps), True)]
    jobs += [(v.depth(np.mean(p, 0)), LineString(v(np.array(p))[0]).buffer(rad * k), False) for p, rad in h["fingers"]]
    for _, g, is_back in sorted(jobs, key=lambda j: j[0]):
        pen.shape(g, w=1.7)
        if is_back and v.depth(h["back"]) > .25:                                    # tendon grooves between the knuckles
            [pen.line(q, SOFT, 1.4) for q in h["groove"]]


def draw_face(pen, f):
    """Chapter 06, action units 4 + 5 + 7: brows down and together, eyes wide and fixed, jaw set."""
    h, kind = f.head, f.b.face
    for s in (1, -1):
        lift = {"determined": (.004, .019)}[kind]          # inner and outer end of the brow
        eye = [(h.u(.0045 - .0015 * math.cos(q) + .0062 * math.sin(q) - .004), s * (.46 + .20 * math.cos(q))) for q in np.linspace(0, 6.3, 30)]
        P = [h.at(*e) for e in eye]
        turned = np.ptp(pen.v(np.array([p for p, _ in P]))[0][:, 0]) < .0095 * pen.v.s   # seen edge-on: the eye is left out
        if not turned and min(pen.v.depth(p - c) for p, c in P) > -.004:
            xy = pen.v(np.array([p for p, _ in P]))[0]
            pen.shape(MultiPoint(xy).convex_hull, (1, 1, .995), 1.3)
            p, c = h.at(h.u(.0005), s * .40)
            pen.shape(MultiPoint(pen.v(p)[0]).buffer(.0050 * pen.v.s).intersection(MultiPoint(xy).convex_hull), INK, .4)
        pen.surface(h, [(h.u(lift[0] + (lift[1] - lift[0]) * t), s * (.17 + .60 * t)) for t in np.linspace(0, 1, 16)], INK, 2.6 if turned else 4.4)
    if kind == "determined":                                                        # clenched teeth
        m = [(h.u(-.0435 + .0045 * math.sin(q)), .40 * math.cos(q)) for q in np.linspace(0, 6.3, 40)]
        P = [h.at(*e) for e in m]
        P = [p for p, c in P if pen.v.depth(p - c) > .002]
        if len(P) > 5:
            pen.shape(MultiPoint(pen.v(np.array(P))[0]).convex_hull, (1, 1, .995), 1.5)
            pen.surface(h, [(h.u(-.0435), a) for a in np.linspace(-.36, .36, 20)], INK, 1.0)


def draw_head(pen, f):
    h = f.head
    pen.shape(h.outline(pen.v))
    n = len(h.rings)
    arc = lambda y, w: [(h.u(y), a) for a in np.linspace(-w, w, 40)]
    if f.b.face:
        pen.surface(h, [(h.u(y), 0) for y in np.linspace(.056, .022, 20)])
        pen.surface(h, arc(-.027, .20), INK, 1.5)
        skin = h.outline(pen.v)
        pen.c.save()                                                # nothing on the face may cross its edge
        pen.path(list(skin.exterior.coords), True)
        pen.c.clip()
        draw_face(pen, f)
        pen.c.restore()
        pen.path(list(skin.exterior.coords), True)
        pen.c.set_source_rgb(*INK)
        pen.c.set_line_width(2.6 * pen.w)
        pen.c.stroke()
    else:
        pen.surface(h, [(i, 0) for i in np.linspace(3, n - 2, 40)])  # middle of the face
        pen.surface(h, arc(0, 1.35))                                # eyes: half the height of the head
        pen.surface(h, arc(-.029, .22))                             # nose base
        pen.surface(h, arc(-.043, .42))                             # mouth
    for s in (1, -1):                                               # ear: from brow to nose base
        pen.surface(h, [(h.u(-.011 + .019 * math.sin(q)), s * (1.72 + .17 * math.cos(q))) for q in np.linspace(0, 6.3, 26)])


def torso_lines(pen, f):
    t, n = f.torso, f.n
    waist, chest, top = 4 * n, 6 * n, 9 * n - 2
    pen.surface(t, [(i, 0) for i in range(n // 2, top + 1)])                             # front centre line
    pen.surface(t, [(chest, a) for a in np.linspace(-1.5, 1.5, 50)])                    # chest line
    pen.surface(t, [(waist, a) for a in np.linspace(-1.55, 1.55, 50)])                  # waist
    pen.surface(t, [(chest - .1 * n - 1.45 * n * (abs(a) / 1.1) ** 1.6, a) for a in np.linspace(-1.1, 1.1, 60)])   # rib arch
    if pen.v.depth(f.b.Rp[:, 2]) < -.25:                                                # seen from behind
        pen.surface(t, [(i, math.pi) for i in np.linspace(n * .6, top, 60)])            # spine
        for s in (1, -1):                                                               # lower edge of the buttocks
            pen.surface(t, [(n * .95 + n * 1.1 * u ** 2.2, math.pi + s * (.10 + 1.05 * u)) for u in np.linspace(0, 1, 30)], INK, 1.7)


SECTIONS = {"thigh": (.42,), "shank": (.26, .93), "uarm": (.42,), "farm": (.22, .93)}
RANGE = {"thigh": (-.20, 1.12), "shank": (-.12, 1.09), "uarm": (-.24, 1.14), "farm": (-.15, 1.03)}


STEEL = {"near": (.80, .83, .87), "far": (.62, .66, .73)}


def draw_held(pen, w):
    flat = lambda k: MultiPoint(pen.v(np.array(w[k]))[0]).convex_hull
    side = pen.tone or "near"
    for k, col in (("handle", (.45, .32, .24)), ("collar", (.50, .53, .58)), ("blade", STEEL[side])):
        g = flat(k)
        if g.geom_type != "Polygon":                    # seen edge-on
            g = g.buffer(.002 * pen.v.s)
        pen.shape(g, col, 2.0)
    pen.line(w["edge"], (.97, .98, 1), 1.6)
    pen.shape(MultiPoint(pen.v(w["hole"])[0]).buffer(.0042 * pen.v.s), (.25, .27, .32), .6)


def draw_volumes(pen, f, anatomy=None, only=None, ghost=None):
    b, v = f.b, pen.v
    mid = lambda L: L.rings[len(L.rings) // 2][0]
    jobs = []
    T = v.depth(b.W)
    axis = np.array([r[0] for r in f.torso.rings])

    def beside(p, d):
        """In front of or behind the trunk is judged at the height of the part itself: a leaning chest is not where the waist is."""
        rel = v.depth(p) - v.depth(axis[int(np.argmin(np.linalg.norm(axis - p, axis=1)))])
        return max(d, T + .003 + rel * .01) if rel > 0 else min(d, T - .001 + rel * .01)

    for s in "LR":
        for kind in ("thigh", "shank", "uarm", "farm"):
            L = f.parts[kind + s]
            d = v.depth(mid(L))
            if kind == "thigh":                     # in side view the near thigh passes in front of the pelvis
                near = v.depth(b.leg[s]["hip"]) - v.depth(b.P) > .035
                d = T + .02 if near or d > T + .075 else min(d, T - .001)
            if kind == "uarm":
                d = beside(b.arm[s]["shoulder"] * .6 + mid(L) * .4, v.depth(b.arm[s]["shoulder"]) * .6 + d * .4)
            if kind == "farm":
                d = beside(mid(L), d)
            jobs.append((d, "limb", kind, s))
        jobs.append((beside(f.fist(s)["at"], v.depth(f.fist(s)["at"]) + .004), "fist", "", s))
        if getattr(f, "held", None):                    # a weapon goes under the fingers that hold it
            at = f.held[s]["root"] * .5 + f.held[s]["tip"] * .5
            jobs.append((min(beside(at, v.depth(at)), jobs[-1][0] - .0005), "held", "", s))
        jobs.append((v.depth(f.foot(s)["at"]) - .004, "foot", "", s))
        if anatomy:
            jobs.append((v.depth(b.leg[s]["knee"] + b.leg[s]["front"] * .032) + .012, "kneecap", "", s))
    jobs += [(T, "torso", "", ""), (T + .001 if v.depth(b.Rc[:, 2]) >= 0 else T + .002, "neck", "", ""), (max(v.depth(b.H) + .012, T + .0025), "head", "", "")]
    for d, what, kind, s in sorted(jobs, key=lambda j: j[0]):
        out = v.depth(b.Rp[:, 0]) * (1 if s == "L" else -1)           # by side of the body, so it cannot flicker
        pen.tone = "far" if s and out < -.25 else "near"
        if what == "torso":
            pen.shape(f.torso.outline(v))
            if anatomy:
                anatomy.torso(pen, f)
            else:
                torso_lines(pen, f)
        elif what == "kneecap":
            anatomy.kneecap(pen, f, s)
        elif what == "neck":
            pen.shape(f.neck.outline(v))
        elif what == "head":
            draw_head(pen, f)
        elif what == "held":
            draw_held(pen, f.held[s])
        elif what == "fist" and b.arm[s]["curl"] is not None:
            draw_hand(pen, f.hand(s))
        elif what in ("fist", "foot"):
            part = getattr(f, what)(s)
            block(pen, part)
            for l in part["lines"]:
                if what == "foot" and v.depth(b.leg[s]["foot"][:, 1]) < 0:
                    continue
                pen.line(l, SOFT, 1.4)
        else:
            L = f.parts[kind + s]
            pen.shape(L.outline(v))
            if anatomy:
                anatomy.limb(pen, f, kind, s)
                continue
            lo, hi = RANGE[kind]
            for t in SECTIONS[kind]:
                # rings are spaced by profile row, so look for the nearest along the bone
                ax = L.rings[-1][0] - L.rings[0][0]
                pos = [((r[0] - L.rings[0][0]) @ ax) / (ax @ ax) for r in L.rings]
                pen.ring(L, int(np.argmin([abs(p - (t - lo) / (hi - lo)) for p in pos])))


def draw_gesture(pen, f, masses=False, joints=False):
    b = f.b
    t, n = f.torso, f.n
    draw_head(pen, f)
    spine = [b.H + b.Rh @ V(0, -.045, -.012), b.N, b.W + b.Rc @ V(0, .11, .0), b.W, b.P, b.P + b.Rp @ V(0, -.058, 0)]
    pen.line(smooth(np.array(spine), 14), GUIDE if not masses else INK, 3.0)
    w = lambda i: [t.rings[i][0] + t.rings[i][1] * t.rings[i][3] * k for k in (-1.12, 1.12)]
    sh = [b.arm["R"]["shoulder"], b.arm["L"]["shoulder"]]
    ex = (sh[1] - sh[0]) * .12
    pen.line([sh[0] - ex, sh[1] + ex], INK, 2.4)
    pen.line(w(6 * n), INK, 2.0)
    pen.line(w(4 * n), INK, 2.0)
    hips = [b.leg["R"]["hip"] + b.Rp @ V(-.03, .02, 0), b.leg["L"]["hip"] + b.Rp @ V(.03, .02, 0)]
    pen.line(hips, INK, 2.4)
    if masses:
        for i in (0, 1):
            pen.line([sh[i], w(6 * n)[i]], INK, 2.2)
        pen.surface(t, [(5.9 * n - 1.45 * n * (abs(a) / 1.1) ** 1.6, a) for a in np.linspace(-1.1, 1.1, 60)], INK, 2.0)
        crotch = b.P + b.Rp @ V(0, -.058, .01)
        for h in hips:
            pen.line([h, crotch], INK, 2.2)
    if joints:
        for s in "LR":
            g, a = b.leg[s], b.arm[s]
            pen.line([g["hip"], g["knee"], g["ankle"]], INK, 2.4)
            pen.line([a["shoulder"], a["elbow"], a["wrist"]], INK, 2.4)
            block(pen, f.fist(s), 2.0)
            block(pen, f.foot(s), 2.0)
            for p in (g["hip"], g["knee"], g["ankle"], a["shoulder"], a["elbow"], a["wrist"]):
                pen.dot(p)
