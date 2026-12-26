"""Tests of the run: joint ranges, sliding, floor contact, limb lengths, loop and smoothness."""
import numpy as np

import run_cycle as R
from check3d import angles, check
from mannequin import ANKLE_UP, SHANK, THIGH, V


def sole(b, s):
    g = b.leg[s]
    T = g["toe"] if g["toe"] is not None else g["foot"]
    ball = g["ankle"] + g["foot"] @ V(0, -ANKLE_UP, R.BALL)
    return dict(heel=g["ankle"] + g["foot"] @ V(0, -ANKLE_UP, R.HEEL), ball=ball, tip=ball + T @ V(0, 0, R.TIP - R.BALL))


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
        flat = [q["ball"][2] + R.STRIDE * p for p, q in stand if .06 <= p <= .30]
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
    out["largest joint change in 1/25 s"] = f"{(d * n / 17).max():.0f} degrees, {list(angles(B[0]))[int((d).argmax())]}"
    h = [b.P[1] for b in B]
    out["body lowest / highest at"] = f"{P[int(np.argmin(h))] % .5:.2f} (support) / {P[int(np.argmax(h))] % .5:.2f} of each step; flight is {R.STANCE} to 0.50"
    out["both feet off the ground"] = f"{sum(1 for p in P if p > R.STANCE and not (.5 <= p <= .5 + R.STANCE)) / n * 100:.0f}% of the cycle"
    out["ground speed"] = f"{R.STRIDE / R.CYCLE:.2f} body heights per second"
    return out


if __name__ == "__main__":
    for k, v in report().items():
        print(f"{k}: {v}")
