"""Measure a set of poses against the body in body.py.

    python pose_check.py ../data/reference_cycles.json
    python pose_check.py movement.json --height 128

Input: {"cycles": {name: {"cycle_seconds", "loop", "frames": [pose, ...]}}} or a single such entry.
CHECK = past a joint's own range, or a foot that slides. It may be intended. The rest is measurement.
"""
import argparse
import json

import body

TOUCH = 0.008


def planted(j, side):
    return {k for k in ("heel", "ball") if j[f"{k}_{side}"][1] <= TOUCH}


def report(name, c, height):
    fr, js = c["frames"], [body.joints(p) for p in c["frames"]]
    dt = c["cycle_seconds"] / len(fr)
    print(f"\n== {name}: {len(fr)} frames, {1 / dt:.1f} fps")
    flags = 0
    for i, p in enumerate(fr, 1):
        for s, side in enumerate(("near", "far")):
            vals = {"hip": p["thigh"][s] + p.get("lean", 0), **{k: p[k][s] for k in ("knee", "ankle", "shoulder", "elbow")}}
            for k, v in vals.items():
                lo, hi = body.LIMITS[k]
                if not lo <= v <= hi:
                    flags += 1
                    print(f"  CHECK frame {i}: {side} {k} at {v:.0f}, own range {lo} to {hi}")
    print("  hip height, % of body:", [round(j["hip"][1] * 100, 1) for j in js])
    print("  support:", ["+".join(s for s in ("near", "far") if planted(j, s)) or "air" for j in js])
    if c.get("loop"):
        steps = []
        for i, a in enumerate(js):
            b = js[(i + 1) % len(js)]
            moves = [a[f"{k}_{s}"][0] - b[f"{k}_{s}"][0] for s in ("near", "far") for k in planted(a, s) & planted(b, s)]
            if moves and max(moves) > 0:
                steps.append(max(moves))
        if steps:
            mean = sum(steps) / len(steps)
            print("  planted foot travel, % of body per frame:", [round(s * 100, 1) for s in steps])
            print(f"  matching ground speed: {mean / dt:.2f} body heights/s = {mean / dt * height:.0f} px/s at {height} px tall")
            if max(steps) > 1.35 * min(steps):
                flags += 1
                print("  CHECK the planted foot moves unevenly and will slide")
    return flags


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--height", type=int, default=128)
    a = ap.parse_args()
    d = json.load(open(a.file, encoding="utf-8"))
    n = sum(report(k, c, a.height) for k, c in d.get("cycles", {a.file: d}).items())
    print(f"\n{n} item(s) to check")
