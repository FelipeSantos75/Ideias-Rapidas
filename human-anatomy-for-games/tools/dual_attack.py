"""Two-weapon combo: coil, shoulder rush, four alternating cuts, deep coil, rising spin, heavy landing.

Built as separate drawings with their own durations, not as a smooth curve (chapters 07 and 08):
  the trunk turns from chest to back on every cut and carries the arm; the hands stay near the chest and the blade travels far;
  the weapon that is not cutting is already loaded behind; every cut runs in another plane and at another height;
  held drawings (coils, rush, hit, landing) sit between very fast ones.
Axes: x = the figure's left (away from the viewer in side view), y = up, z = forward.
"""
import math

import numpy as np

import mannequin as M
from mannequin import V, Body, rot, unit

BALL, UP = .074, M.ANKLE_UP
PROP = dict(leg=1, uarm=1, farm=1, foot=1, head=None, hand=1)
SH = {s: V(M.SHOULDER_X * x, -M.SHOULDER_DROP, 0) for s, x in (("L", 1), ("R", -1))}


def K(name, ms, P, hips, chest, head, R, L, fL, fR, cut="", spin=False):
    """R, L: hand from the neck, blade direction, elbow direction. fL, fR: ("g", x, z, turn, heel) on the floor or ("a" / "s", thigh, shank, toes) in the air.
    spin: hands, blades and elbows are written in the turned chest's own frame (yaw only)."""
    return dict(name=name, ms=ms, P=P, hips=hips, chest=chest, head=head, R=R, L=L, fL=fL, fR=fR, cut=cut, spin=spin)


KEYS = [
    K("guard", 200, (0, .425, 0), (-32, 6, 0), (-42, 16, 0), (-6, 4, 0),
      ((-.17, .07, -.19), (.05, .62, .78), (-.6, .1, -.8)), ((.03, -.19, .22), (.02, .45, .90), (.5, -1, -.1)),
      ("g", .055, .200, 6, 0), ("g", -.095, -.165, -48, 6)),
    K("coil", 60, (.020, .365, -.045), (-34, 14, 4), (-68, 32, 4), (-10, 10, 0),
      ((-.17, -.17, -.17), (-.10, .25, -.95), (-.5, .1, -1)), ((-.10, -.19, .13), (-.35, .80, .45), (.5, -.6, .6)),
      ("g", .055, .200, 0, 0), ("g", -.095, -.165, -56, 0)),
    K("coil", 140, (.045, .315, -.050), (-34, 20, 2), (-82, 44, 0), (-14, 12, 0),
      ((-.16, -.19, -.17), (-.10, .10, -.98), (-.5, .2, -1)), ((-.13, -.21, .10), (-.45, .75, .30), (.4, -.6, .8)),
      ("g", .055, .200, -4, 0), ("g", -.095, -.165, -58, 0)),
    K("launch", 50, (0, .350, .210), (-30, 34, 0), (-58, 60, 0), (-6, 14, 0),
      ((-.17, -.02, -.22), (-.15, .35, -.92), (-.5, .7, -.6)), ((-.03, -.23, .13), (-.10, .25, .95), (.6, -.6, .3)),
      ("a", (.10, -.04, .99), (0, -.90, -.10), 0), ("g", -.095, -.150, -18, 62)),
    K("rush", 60, (0, .315, .600), (-26, 46, 0), (-56, 74, 0), (-4, 16, 0),
      ((-.15, .10, -.24), (-.10, .80, -.55), (-.4, 1, -.3)), ((.00, -.22, .16), (.05, -.10, .99), (.7, -.5, .1)),
      ("a", (.12, -.18, .98), (0, -.72, .52), -16), ("a", (-.06, -.62, -.78), (0, -.20, -.98), 66)),
    K("rush", 60, (0, .305, .900), (-26, 46, 0), (-58, 72, 0), (-4, 16, 0),
      ((-.15, .11, -.23), (-.10, .84, -.50), (-.4, 1, -.3)), ((.00, -.22, .15), (.05, -.10, .99), (.7, -.5, .1)),
      ("g", .055, 1.200, 4, -16), ("a", (-.06, -.66, -.74), (0, -.17, -.98), 66)),
    # four cuts: hands near the chest, trunk from chest to back and back again, feet and height change every time
    K("cut 1", 40, (.01, .360, 1.050), (-2, 30, -4), (4, 42, -6), (0, 10, 0),
      ((-.09, .02, .26), (-.12, .62, .78), (-1, .3, 0)), ((.13, -.16, -.04), (.20, .75, .55), (.9, -.5, -.6)),
      ("g", .055, 1.200, 6, 0), ("g", -.095, .800, -16, 52), "R"),
    K("cut 1", 60, (.02, .345, 1.090), (22, 28, -6), (62, 42, -10), (2, 10, 0),
      ((.08, -.23, .17), (.25, -.66, .70), (-.5, .2, .8)), ((.10, -.05, -.22), (.05, .45, -.89), (.6, -.2, -1)),
      ("g", .055, 1.200, 10, 0), ("g", -.095, .800, 6, 56), "R"),
    K("cut 2", 40, (.01, .425, 1.140), (0, 14, 2), (-2, 20, 4), (0, 4, 0),
      ((-.13, -.15, .05), (.00, .85, .52), (-.9, -.6, -.3)), ((.07, -.10, .27), (.08, .45, .89), (.9, -.4, 0)),
      ("g", .055, 1.200, 8, 0), ("g", -.095, .960, -20, 46), "L"),
    K("cut 2", 60, (-.01, .455, 1.140), (-30, 7, 5), (-72, 0, 10), (-4, 0, 0),
      ((-.15, .04, -.16), (-.10, .75, -.65), (-1, .1, -.6)), ((.00, .11, .27), (-.25, .92, .30), (.5, -.2, 1)),
      ("g", .055, 1.200, 0, 10), ("g", -.095, .980, -52, 0), "L"),
    K("cut 3", 40, (.00, .435, 1.300), (8, 16, 0), (8, 22, 0), (0, 4, 0),
      ((-.09, .02, .28), (-.15, .52, .84), (-1, .1, 0)), ((.13, -.12, .00), (.10, .85, .50), (.9, -.5, -.6)),
      ("g", .055, 1.200, 30, 44), ("g", -.060, 1.500, 0, -14), "R"),
    K("cut 3", 60, (.01, .400, 1.380), (34, 16, -4), (80, 22, -8), (4, 2, 0),
      ((.13, -.07, .22), (.62, .20, .75), (-.3, .2, 1)), ((.08, .08, -.20), (.00, .85, -.50), (.7, .5, -.8)),
      ("g", .055, 1.200, 42, 40), ("g", -.060, 1.500, 6, 0), "R"),
    K("cut 4", 40, (.01, .390, 1.550), (6, 28, 2), (4, 40, 4), (0, 10, 0),
      ((-.13, -.16, .05), (.00, .75, .65), (-.9, -.6, -.3)), ((.06, .03, .28), (.05, .60, .80), (.9, .2, 0)),
      ("g", .060, 1.920, 6, -18), ("g", -.060, 1.500, -10, 40), "L"),
    K("cut 4", 80, (.040, .300, 1.725), (-24, 32, 2), (-66, 52, 3), (-6, 12, 0),
      ((-.17, -.10, -.16), (-.15, .45, -.88), (-1, .3, -.6)), ((-.08, -.25, .19), (-.25, -.62, .74), (.3, .0, 1)),
      ("g", .060, 1.920, 0, 0), ("g", -.060, 1.500, -34, 24), "L"),
    K("deep coil", 150, (.055, .270, 1.680), (-32, 24, 0), (-90, 48, 0), (-16, 6, 0),
      ((-.17, -.19, -.16), (-.15, .05, -.98), (-.6, .3, -1)), ((-.17, -.20, .05), (-.55, .55, -.62), (.2, -.5, 1)),
      ("g", .060, 1.920, -6, 0), ("g", -.060, 1.500, -52, 0)),
    # rising spin: the turn opens the arms, the blades draw a ring
    K("spin", 40, (0, .450, 1.840), (0, 14, 0), (-22, 18, 0), (6, -6, 0),
      ((-.24, -.12, .06), (-.75, .35, .55), (-.6, -.3, -1)), ((.10, -.13, .20), (.40, .65, .65), (1, -.5, .2)),
      ("g", .060, 1.920, 10, 48), ("a", (-.12, .10, .98), (.0, -.97, -.20), 10), "both", True),
    K("spin", 40, (0, .610, 1.900), (80, 4, 0), (88, 6, 0), (60, -6, 0),
      ((-.35, .00, .06), (-.78, .60, .20), (-.4, -.6, -1)), ((.35, -.02, .02), (.90, .42, .10), (.4, -.8, -.5)),
      ("a", (.10, -.97, -.22), (0, -.86, -.51), 50), ("a", (-.10, -.05, .99), (0, -.96, -.28), 20), "both", True),
    K("spin", 40, (0, .730, 1.945), (205, 0, 0), (222, 0, 0), (256, -6, 0),
      ((-.37, -.07, .02), (-.93, .24, .20), (-.4, -.8, -.6)), ((.36, .07, -.02), (.86, .50, .05), (.4, -.7, -.7)),
      ("a", (.12, -.98, .10), (0, -.72, -.69), 50), ("a", (-.14, -.45, .88), (0, -.88, -.47), 36), "both", True),
    K("hit", 180, (0, .800, 1.980), (314, -8, -8), (292, -8, -16), (346, -12, 4),
      ((-.29, -.24, -.02), (-.72, -.68, .10), (-.5, -.4, -.8)), ((.24, .24, .06), (.56, .82, .10), (.6, -.5, -.6)),
      ("s", (-.02, -.10, .99), (0, -.97, -.22), 28), ("s", (-.10, -.95, -.30), (0, -.83, -.56), 58), "both", True),
    K("falls", 60, (0, .640, 2.040), (320, -4, 0), (318, -4, 0), (354, 12, 0),
      ((-.12, .22, -.05), (.10, .35, -.93), (-.9, .3, .4)), ((.10, .23, -.03), (-.10, .35, -.93), (.9, .3, .4)),
      ("s", (.08, -.25, .95), (0, -.80, -.60), 14), ("s", (-.18, -.80, .55), (0, -.42, -.90), 44), "", True),
    K("lands", 170, (.030, .290, 1.990), (336, 30, 0), (340, 58, 0), (358, 14, 0),
      ((-.09, -.26, .18), (-.05, -.30, .95), (-1, .2, 0)), ((.09, -.24, .20), (.05, -.22, .97), (1, .2, 0)),
      ("g", .075, 2.220, 8, 0), ("g", -.105, 1.850, -44, 14), "both", True),
    K("rises", 80, (0, .375, 2.010), (330, 16, 0), (324, 34, 0), (355, 10, 0),
      ((-.21, -.02, -.10), (.00, .75, .66), (-.9, -.1, -.7)), ((.08, -.21, .20), (.05, .20, .98), (.8, -.8, 0)),
      ("g", .060, 2.220, 8, 0), ("g", -.100, 1.855, -48, 6), "", True),
]
T = np.cumsum([0] + [k["ms"] for k in KEYS])[:-1] / 1000.0
LENGTH = sum(k["ms"] for k in KEYS) / 1000.0
TRAVEL = 2.020                                                                # the last stance is the guard, this much further on


def curve(T, Y):
    """Smooth through the keys without passing them."""
    T, Y = np.array(T, float), np.array(Y, float)
    h, d = np.diff(T)[:, None], np.diff(Y, axis=0) / np.diff(T)[:, None]
    m = np.zeros_like(Y)
    a, b = d[:-1], d[1:]
    w1, w2 = 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]
    with np.errstate(divide="ignore", invalid="ignore"):
        m[1:-1] = np.where(a * b > 0, (w1 + w2) / (w1 / a + w2 / b), 0)

    def f(t):
        t = min(max(t, T[0]), T[-1])
        i = min(int(np.searchsorted(T, t, "right")) - 1, len(T) - 2)
        H, u = T[i + 1] - T[i], (t - T[i]) / (T[i + 1] - T[i])
        return ((2 * u ** 3 - 3 * u ** 2 + 1) * Y[i] + (u ** 3 - 2 * u ** 2 + u) * H * m[i]
                + (-2 * u ** 3 + 3 * u ** 2) * Y[i + 1] + (u ** 3 - u ** 2) * H * m[i + 1])
    return f


def _arm(k, s):
    """Hand from the shoulder, blade and elbow direction, all in the chest's own frame."""
    hand, blade, pole = (V(*v) for v in k[s])
    F = rot(k["chest"][0]) if k["spin"] else np.eye(3)
    R = rot(*k["chest"]).T @ F
    return R @ hand - SH[s], unit(R @ unit(blade)), R @ unit(pole)


def _build():
    C = {n: curve(T, [k[n] for k in KEYS]) for n in ("P", "hips", "chest", "head")}
    for s in "LR":
        A = [_arm(k, s) for k in KEYS]
        C["way" + s] = curve(T, [unit(a[0]) for a in A])
        C["far" + s] = curve(T, [[np.linalg.norm(a[0])] for a in A])
        C["blade" + s] = curve(T, [a[1] for a in A])
        C["pole" + s] = curve(T, [a[2] for a in A])
    return C


C = _build()


def grip(a, blade):
    """Thumb direction and tilt of a blade in the closed hand. A held handle tilts 35 to 125 degrees from the forearm, no further."""
    d = unit(a["wrist"] - a["elbow"])
    q = math.degrees(math.acos(np.clip(unit(blade) @ d, -1, 1)))
    return unit(blade - d * (blade @ d)), min(max(q, 35), 125)


def hold(b, s, thumb, tilt):
    a = b.arm[s]
    d = unit(a["wrist"] - a["elbow"])
    t, q = unit(thumb - d * (thumb @ d)), math.radians(tilt)
    a["palm"] = np.cross(t, d) * (1 if s == "R" else -1)
    a["blade"], a["edge"] = d * math.cos(q) + t * math.sin(q), d * math.sin(q) - t * math.cos(q)


def _leg(f, s, prop, yaw):
    x, ft, k = (1 if s == "L" else -1), prop["foot"], prop["leg"]
    if f[0] in "as":                                                          # directions turned with the hips, or as seen from the side
        F = rot(yaw) if f[0] == "a" else np.eye(3)
        th, sh = F @ unit(V(*f[1])), F @ unit(V(*f[2]))
        F = rot(yaw) @ rot(0, f[3])
        return dict(thigh=tuple(th), shank=tuple(sh), foot=F, toe=F)
    _, fx, fz, turn, heel = f
    F, flat = rot(turn, heel), rot(turn, min(heel, 0))
    rise = (BALL + .036) * math.sin(math.radians(max(-heel, 0)))              # toes up: the foot rolls on its heel
    ball = V(fx, rise * ft, fz * k)
    return dict(ankle=tuple(ball + F @ V(0, UP, -BALL) * ft), pole=tuple(rot(turn * .8) @ V(.16 * x, .1, 1)), foot=F, toe=flat)


def _clear(g, hip, prop):
    """A foot in the air never goes through the floor: with other proportions the shin is raised until it is clear."""
    while "shank" in g:
        ankle = hip + unit(V(*g["thigh"])) * M.THIGH * prop["leg"] + unit(V(*g["shank"])) * M.SHANK * prop["leg"]
        if min((ankle + g["foot"] @ V(0, -UP, z) * prop["foot"])[1] for z in (-.036, .110)) > .004:
            break
        g["shank"] = tuple(unit(V(*g["shank"])) + V(0, .04, 0))
    return g


def pose(t, prop=PROP, i=None):
    """Drawing i, or (arms and trunk only) the body between two drawings: that is what the blade marks are made of."""
    k = KEYS[i if i is not None else min(int(np.searchsorted(T, t + 1e-9, "right")) - 1, len(T) - 1)]
    if i is not None:
        t = T[i]
    P, hip, che, hea = C["P"](t).copy(), rot(*C["hips"](t)), rot(*C["chest"](t)), rot(*C["head"](t))
    m = prop["leg"]
    P = V(P[0], UP * prop["foot"] + (P[1] - UP) * m, P[2] * m)
    legs = {s: _clear(_leg(k["f" + s], s, prop, C["hips"](t)[0]), P + hip @ V(M.HIP_X * (1 if s == "L" else -1), 0, 0), prop) for s in "LR"}
    size = {"THIGH": m, "SHANK": m, "UPPER_ARM": prop["uarm"], "FOREARM": prop["farm"]}
    old = {n: getattr(M, n) for n in size}
    for n, v in size.items():
        setattr(M, n, old[n] * v)
    N = P + hip @ V(0, M.WAIST_UP, .004) + che @ V(0, M.CHEST_UP, -.006)
    arms, arm = {}, (prop["uarm"] + prop["farm"]) / 2
    for s in "LR":
        q = SH[s] + unit(C["way" + s](t)) * C["far" + s](t)[0] * arm
        arms[s] = dict(wrist=tuple(N + che @ q), pole=tuple(che @ C["pole" + s](t)), curl=.95)
    b = Body(tuple(P), hip, che, hea, legs, arms)
    for n, v in old.items():
        setattr(M, n, v)
    if prop["head"]:
        b.H = b.N + unit(che @ V(0, 1, .12) + hea @ V(0, 1, .12)) * .020 + hea @ V(0, .066 * prop["head"] - .030, .030)
    for s in "LR":
        if "thumb" + s in C:
            hold(b, s, che @ C["thumb" + s](t), C["tilt" + s](t)[0])
    b.face = "determined"
    return b


def _grips():
    """The hands are read once in every drawing, then the roll of the hand is what gets interpolated: a blade cannot flip."""
    for s in "LR":
        got = []
        for i, t in enumerate(T):
            b = pose(t, i=i)
            th, q = grip(b.arm[s], b.Rc @ unit(C["blade" + s](t)))
            got.append((b.Rc.T @ th, [q]))
        C["_t" + s], C["_q" + s] = curve(T, [x[0] for x in got]), curve(T, [x[1] for x in got])
    for s in "LR":
        C["thumb" + s], C["tilt" + s] = C["_t" + s], C["_q" + s]


_grips()


def cleaver(b, s, at, size=1.0):
    """Handle and blade as flat shapes in space, held in the closed hand."""
    a = b.arm[s]
    u, e = a["blade"], a["edge"]
    p = lambda along, out: at + (u * along + e * out) * size
    return dict(handle=[p(-.034, .007), p(.040, .007), p(.040, -.007), p(-.034, -.007)],
                collar=[p(.040, .012), p(.055, .012), p(.055, -.012), p(.040, -.012)],
                blade=[p(.055, -.013), p(.180, -.013), p(.188, -.004), p(.180, .052), p(.120, .060), p(.066, .052), p(.055, .040)],
                edge=[p(.181, .042), p(.120, .050), p(.066, .042)], hole=p(.170, .004), tip=p(.184, .024), root=p(.060, .014))


def sweep(i, s, prop=PROP, n=22, size=1.0):
    """The blade on its way from drawing i-1 to drawing i, as a list of cleavers."""
    out = []
    for t in np.linspace(T[i - 1], T[i], n):
        b = pose(t, prop)
        a = b.arm[s]
        out.append(cleaver(b, s, a["wrist"] + unit(a["wrist"] - a["elbow"]) * .040 * prop["hand"], size))
    return out
