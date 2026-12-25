"""Check a 3D pose against chapter 02 (joint ranges) and chapter 07 (balance)."""
import math

import numpy as np
from shapely.geometry import MultiPoint, Point

from body import MASS
from mannequin import ANKLE_UP, unit

RANGE = {"hip forward/back": (-18, 132), "hip outward": (-30, 45), "knee": (0, 140), "elbow": (0, 147),
         "trunk twist": (-62, 62), "trunk side bend": (-60, 60), "trunk bend": (-53, 91), "neck turn": (-85, 85)}


def _yaw(R):
    return math.degrees(math.atan2(R[0, 2], R[2, 2]))


def _pitch(R):
    return math.degrees(math.asin(np.clip(-R[1, 2], -1, 1)))


def angles(b):
    out = {}
    T = b.Rp.T @ b.Rc
    out["trunk twist"], out["trunk bend"] = _yaw(T), _pitch(T)
    out["trunk side bend"] = math.degrees(math.atan2(T[1, 0], T[1, 1]))
    out["neck turn"] = _yaw(b.Rc.T @ b.Rh)
    for s, x in (("L", 1), ("R", -1)):
        g, a = b.leg[s], b.arm[s]
        d = b.Rp.T @ unit(g["knee"] - g["hip"])
        out["hip forward/back " + s] = math.degrees(math.atan2(d[2], -d[1]))
        out["hip outward " + s] = math.degrees(math.asin(np.clip(d[0] * x, -1, 1)))
        out["knee " + s] = math.degrees(math.acos(np.clip(unit(g["knee"] - g["hip"]) @ unit(g["ankle"] - g["knee"]), -1, 1)))
        out["elbow " + s] = math.degrees(math.acos(np.clip(unit(a["elbow"] - a["shoulder"]) @ unit(a["wrist"] - a["elbow"]), -1, 1)))
        out["arm raised " + s], out["collarbone lift " + s] = a["raised"], a["clavicle"]
    return out


def mass_centre(b):
    mix = lambda p, q, t: p + (q - p) * t
    parts = [(MASS["head"], b.H), (MASS["trunk"], mix(b.P, b.N, .55))]
    for s in "LR":
        g, a = b.leg[s], b.arm[s]
        parts += [(MASS["upper_arm"], mix(a["shoulder"], a["elbow"], .58)), (MASS["forearm"], mix(a["elbow"], a["wrist"], .68)),
                  (MASS["thigh"], mix(g["hip"], g["knee"], .39)), (MASS["shank"], mix(g["knee"], g["ankle"], .60))]
    return sum(m * p for m, p in parts) / sum(m for m, _ in parts)


def support(b, tol=.012):
    pts = []
    for g in b.leg.values():
        T = g["toe"] if g["toe"] is not None else g["foot"]
        ball = g["ankle"] + g["foot"] @ np.array([0, -ANKLE_UP, .074])
        for z, w in ((-.036, .019), (.074, .032)):
            pts += [g["ankle"] + g["foot"] @ np.array([i * w, -ANKLE_UP, z]) for i in (-1, 1)]
        pts += [ball + T @ np.array([i * .024, 0, .034]) for i in (-1, 1)]
    return [p for p in pts if p[1] < tol]


def check(b):
    A, bad = angles(b), []
    for k, v in A.items():
        lim = RANGE.get(k) or RANGE.get(k[:-2])
        if lim and not lim[0] <= v <= lim[1]:
            bad.append(f"{k} {v:.0f} (range {lim[0]} to {lim[1]})")
    c, S = mass_centre(b), support(b)
    hull = MultiPoint([(p[0], p[2]) for p in S]).convex_hull if S else None
    return dict(angles=A, outside_range=bad, mass=c, balanced=bool(hull is not None and hull.contains(Point(c[0], c[2]))),
                lowest=min(p[1] for p in S) if S else None)
