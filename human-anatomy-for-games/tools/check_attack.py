"""Tests the two-weapon combo: joints, feet, balance in the held drawings, trunk turns, blades and hands against the body."""
import numpy as np
from shapely.geometry import MultiPoint, Point

import dual_attack as D
from check3d import check, mass_centre
from mannequin import Figure


def inside(p, loft):
    """True if the point is inside a volume made of rings."""
    k = min(range(len(loft.rings)), key=lambda i: np.linalg.norm(loft.rings[i][0] - p))
    cen, x, z, w, d, _ = loft.rings[k]
    q = p - cen
    return abs(q @ np.cross(z, x)) < .02 and ((q @ x) / w) ** 2 + ((q @ z) / d) ** 2 < .92


def stands(b, f):
    """The body weight falls between the soles."""
    m, S = mass_centre(b), [p for s in "LR" for q in f.foot(s)["blocks"] for p in q if p[1] < .012]
    return bool(MultiPoint([(p[0], p[2]) for p in S]).convex_hull.contains(Point(m[0], m[2])))


def report(figure=Figure, prop=D.PROP, weapon=1.0):
    out, B = {}, [D.pose(0, prop, i) for i in range(len(D.KEYS))]
    F = [figure(b) for b in B]
    name = lambda i: f"{i} {D.KEYS[i]['name']}"
    out["joints outside range"] = {name(i): r for i, b in enumerate(B) if (r := check(b)["outside_range"])} or "none"
    low = {(name(i), s): round(100 * min(p[1] for q in f.foot(s)["blocks"] for p in q), 1) for i, f in enumerate(F) for s in "LR"}
    out["feet through the floor"] = {k: v for k, v in low.items() if v < -.4} or "none"
    gap = {}
    for i, k in enumerate(D.KEYS):
        for s in "LR":
            if k["f" + s][0] == "g":
                g, want = B[i].leg[s], D._leg(k["f" + s], s, prop, 0)["ankle"]
                gap[(name(i), s)] = round(100 * float(np.linalg.norm(g["ankle"] - want)), 1)
    out["planted feet the leg cannot reach (gap over 0.5)"] = {k: v for k, v in gap.items() if v > .5} or "none"
    slide = {}
    for i in range(1, len(B)):
        for s in "LR":
            a, b = D.KEYS[i - 1]["f" + s], D.KEYS[i]["f" + s]
            if a[0] == b[0] == "g" and a[1:3] != b[1:3]:
                slide[f"{name(i - 1)} to {name(i)}, {s}"] = round(b[2] - a[2], 3)
    out["steps taken with both ends on the floor"] = slide
    out["held drawings standing on the floor, balanced"] = {name(i): stands(b, F[i]) for i, b in enumerate(B)
                                                             if D.KEYS[i]["ms"] >= 100 and D.KEYS[i]["fL"][0] == D.KEYS[i]["fR"][0] == "g"}
    out["trunk turn in each cut, degrees"] = {f"cut {n}": round(abs(D.KEYS[b]["chest"][0] - D.KEYS[a]["chest"][0])) for n, a, b in ((1, 5, 7), (2, 7, 9), (3, 9, 11), (4, 11, 13), ("spin", 14, 18))}
    out["pelvis height over the combo"] = [round(k["P"][1], 2) for k in D.KEYS]
    hit = []
    for i, (b, f) in enumerate(zip(B, F)):
        for s in "LR":
            h = f.hand(s)["at"]
            c = D.cleaver(b, s, h, weapon)
            for u in np.linspace(0, 1, 8):
                p = c["root"] + (c["tip"] - c["root"]) * u
                hit += [(name(i), s, "blade in " + n) for n, L in (("trunk", f.torso), ("head", f.head)) if inside(p, L)]
            hit += [(name(i), s, "hand in " + n) for n, L in (("trunk", f.torso), ("head", f.head)) if inside(h, L) or inside(b.arm[s]["wrist"], L)]
            hit += [(name(i), s, "forearm in head") for u in (.2, .5, .8) if inside(b.arm[s]["elbow"] * (1 - u) + b.arm[s]["wrist"] * u, f.head)]
    out["blade, hand or forearm inside the body"] = sorted(set(hit)) or "never"
    return out


if __name__ == "__main__":
    for k, v in report().items():
        print(f"{k}: {v}")
