"""Tests of the run: joint ranges, sliding, floor contact, limb lengths, loop and smoothness."""
import importlib
import sys

import numpy as np

from shapely.geometry import Point, Polygon

from check3d import angles, check, mass_centre
from mannequin import ANKLE_UP, SHANK, THIGH, Figure, V, unit

R = importlib.import_module(sys.argv[1] if len(sys.argv) > 1 else "run_cycle")      # or hero_run


def sole(b, s):
    g = b.leg[s]
    T = g["toe"] if g["toe"] is not None else g["foot"]
    ball = g["ankle"] + g["foot"] @ V(0, -ANKLE_UP, R.BALL)
    return dict(heel=g["ankle"] + g["foot"] @ V(0, -ANKLE_UP, R.HEEL), ball=ball, tip=ball + T @ V(0, 0, R.TIP - R.BALL))


def fist(a):
    return a["wrist"] + unit(a["wrist"] - a["elbow"]) * .035


def clearance(b, s):
    """Smallest gap between the forearm with its fist and the trunk. Negative means one is inside the other."""
    T, a, gap = b.Rc.T, b.arm[s], 9
    rings = [(np.array(b.torso.ring(i)) - b.N) @ T.T for i in range(len(b.torso.rings))]
    for p in [a["elbow"] + (a["wrist"] - a["elbow"]) * t for t in np.linspace(.25, 1, 7)] + [fist(a)]:
        q = T @ (p - b.N)
        k = min(rings, key=lambda r: abs(r[:, 1].mean() - q[1]))
        g, P = Polygon(k[:, [0, 2]]), Point(q[0], q[2])
        gap = min(gap, (-g.exterior.distance(P) if g.contains(P) else g.distance(P)) - .019)
    return gap


def report(n=136):
    P = [i / n for i in range(n)]
    B = [R.run(p) for p in P]
    out, bad = {}, set()
    for b in B:
        bad |= {q.split(" (")[0].rsplit(" ", 1)[0] for q in check(b)["outside_range"]}
    out["joints outside their range"] = sorted(bad) or "none"
    slide, low, clear = [], [], []
    for s, off in (("R", 0), ("L", .5)):
        rows = [((p + off) % 1, sole(b, s)) for p, b in zip(P, B)]
        stand = sorted(((p, q) for p, q in rows if p <= R.STANCE), key=lambda r: r[0])
        flat = [q["ball"][2] + R.STRIDE * p for p, q in stand if .06 <= p <= R.STANCE * .77]
        slide.append(max(flat) - min(flat))
        low += [min(k[1] for k in q.values()) for _, q in stand]
        clear += [min(k[1] for k in q.values()) for p, q in rows if .50 < p < .93]
    out["planted foot slide, % of height"] = round(max(slide) * 100, 2)
    out["lowest point of the planted foot, % of height"] = (round(min(low) * 100, 2), round(max(low) * 100, 2))
    out["swinging foot clearance, % of height"] = round(min(clear) * 100, 1)
    L = [(np.linalg.norm(g["knee"] - g["hip"]), np.linalg.norm(g["ankle"] - g["knee"])) for b in B for g in b.leg.values()]
    out["bone length error"] = float(np.abs(np.array(L) - [THIGH, SHANK]).max().round(5))
    K = np.array([[v for v in angles(b).values()] for b in B])
    d = np.abs(np.diff(np.vstack([K, K[:1]]), axis=0)).max(0)
    out["largest joint change in 1/25 s"] = f"{(d * n / (R.CYCLE / .04)).max():.0f} degrees, {list(angles(B[0]))[int((d).argmax())]}"
    h = [b.P[1] for b in B]
    out["body lowest / highest at"] = f"{P[int(np.argmin(h))] % .5:.2f} (support) / {P[int(np.argmax(h))] % .5:.2f} of each step; flight is {R.STANCE} to 0.50"
    out["both feet off the ground"] = f"{sum(1 for p in P if p > R.STANCE and not (.5 <= p <= .5 + R.STANCE)) / n * 100:.0f}% of the cycle"
    out["ground speed"] = f"{R.STRIDE / R.CYCLE:.2f} body heights per second"
    for b in B:
        b.torso = Figure(b).torso
    side = [-float((b.Rc.T @ (fist(b.arm["R"]) - b.N))[0]) for b in B]
    out["fist to the side of the breastbone, % of height"] = f"{max(side) * 100:.1f} beside the hip, {min(side) * 100:.1f} in front"
    out["gap between forearm or fist and trunk, % of height"] = round(min(clearance(b, s) for b in B for s in "RL") * 100, 1)
    ahead = [mass_centre(b)[2] - sole(b, "R")["ball"][2] for p, b in zip(P, B) if p <= R.STANCE]
    out["body weight ahead of the planted foot, average, % of height"] = round(float(np.mean(ahead)) * 100, 1)
    b = R.run(R.STANCE)
    t = sole(b, "R")["ball"]
    lean = lambda q: round(float(np.degrees(np.arctan2(q[2] - t[2], q[1] - t[1]))))
    out["line from the pushing foot, degrees from vertical"] = f"to the weight {lean(mass_centre(b))}, to the neck {lean(b.N)}, to the head {lean(b.H)}"
    return out


if __name__ == "__main__":
    for k, v in report().items():
        print(f"{k}: {v}")
