"""Original poses for the construction mannequin, and the measured cycles of docs/11 turned into 3D."""
import json
import math
import os

from mannequin import ANKLE_UP, Body, V, rot


def wind_up():
    """Weight on the bent front leg about to be loaded, rear fist drawn back, front hand measuring distance."""
    return Body((0, .455, 0), rot(-42, 6, 5), rot(-66, 10, -7), rot(-8, 6, 0),
                legs={"L": dict(ankle=(.085, ANKLE_UP, .235), pole=(.35, .1, 1), foot=rot(8)),
                      "R": dict(ankle=(-.125, ANKLE_UP + .025, -.255), pole=(-.55, .1, .8), foot=rot(-48, 16))},
                arms={"L": dict(wrist=(.075, .765, .305), pole=(.5, -1, .1), palm=(-1, 0, 0)),
                      "R": dict(wrist=(-.135, .665, .035), pole=(-.45, -.1, -1), palm=(.3, 1, 0))})


def cycle(name, frame):
    here = os.path.dirname(os.path.abspath(__file__))
    c = json.load(open(os.path.join(here, "..", "data", "reference_cycles.json")))["cycles"][name]
    p = c["frames"][frame]
    swing = (p["thigh"][0] - p["thigh"][1]) / 40            # + when the near leg (figure's right) is ahead
    tw = 5 if name == "walk" else 8
    down = lambda a, side=0: (side, -math.cos(math.radians(a)), math.sin(math.radians(a)))
    legs, arms = {}, {}
    for i, (s, x) in enumerate((("R", -1), ("L", 1))):
        t, k, an = p["thigh"][i], p["knee"][i], p["ankle"][i]
        legs[s] = dict(thigh=down(t, .02 * x), shank=down(t - k, -.02 * x), foot=rot(4 * x, -(t - k + an)),
                       toe=rot(4 * x, max(0, -(t - k + an) - 35)) if t - k + an < 0 else None)
        a, e = p["shoulder"][i] - p["lean"], p["elbow"][i]
        fold = .04 if name == "walk" else .10 + .42 * min(max((a + 25) / 45, 0), 1)     # running: folds in as it comes forward (07)
        arms[s] = dict(upper=down(a, .16 * x), fore=down(a + e, -fold * x), palm=(-x, 0, 0))
    b = Body((0, .5, 0), rot(tw * swing, p["lean"] * .5, 0), rot(-tw * 1.3 * swing, p["lean"] * 1.5, 0), rot(0, 2, 0), legs, arms)
    low = min(min((g["ankle"] + g["foot"] @ V(0, -ANKLE_UP, z))[1] for z in (-.036, .074)) for g in b.leg.values())
    dy = p.get("rise", 0) - low
    return Body((0, .5 + dy, 0), b.Rp, b.Rc, b.Rh, legs, arms), c["names"][frame]


def _foot(x, z, yaw, lift=0):
    """Foot with the ball at (x, z) on the floor. lift raises the heel by that many degrees; the toes stay flat."""
    F = rot(yaw, lift)
    ankle = V(x, 0, z) - F @ V(0, -ANKLE_UP, .074)
    ankle[1] = -(F @ V(0, -ANKLE_UP, .074))[1]
    return dict(ankle=tuple(ankle), foot=F, toe=rot(yaw) if lift else None)


def standing(arm=14, palms=1):
    """Neutral standing, feet slightly apart, arms a little away from the body, palms forward."""
    d = lambda x: (math.sin(math.radians(arm)) * x, -math.cos(math.radians(arm)), 0)
    e = lambda x: (math.sin(math.radians(arm + 5)) * x, -math.cos(math.radians(arm + 5)), .06)
    return Body((0, .513, 0), rot(), rot(0, -1), rot(),
                legs={s: dict(_foot(.062 * x, .070, 9 * x), pole=(.12 * x, 0, 1)) for s, x in (("L", 1), ("R", -1))},
                arms={s: dict(upper=d(x), fore=e(x), palm=(0, 0, palms)) for s, x in (("L", 1), ("R", -1))})


def punch():
    """Rear straight punch in four drawings, built on chapter 07: hips, then chest, then arm."""
    lead = lambda x, y, z: dict(wrist=(x, y, z), pole=(.6, -1, .1), palm=(-1, 0, 0))
    out = []
    for name, P, py, cy, cp, hy, rear, front, arms in (
        ("Load", (-.015, .468, -.035), -34, -62, 6, -4, (-.085, -.150, -52, 0), (.070, .235, 6), (lead(.090, .800, .270), dict(wrist=(-.075, .770, .060), pole=(-.8, -.7, -.7), palm=(1, .1, 0)))),
        ("Hips turn", (-.005, .470, .010), 12, -30, 8, -4, (-.085, -.150, -20, 22), (.070, .235, 6), (lead(.095, .785, .215), dict(wrist=(-.080, .770, .130), pole=(-.7, -1, -.6), palm=(1, .1, 0)))),
        ("Contact", (.005, .464, .046), 32, 52, 12, 6, (-.085, -.150, 5, 42), (.070, .235, 6), (lead(.130, .745, .160), dict(wrist=(.020, .790, .505), pole=(-.6, -1, 0), palm=(0, -1, 0)))),
        ("Recover", (-.005, .470, .000), -8, -24, 7, -2, (-.085, -.150, -28, 14), (.070, .235, 6), (lead(.090, .800, .255), dict(wrist=(-.060, .775, .200), pole=(-.7, -1, -.4), palm=(1, .1, 0))))):
        b = Body(P, rot(py, 5), rot(cy, cp), rot(hy, 5),
                 legs={"L": dict(_foot(*front), pole=(.30, .1, 1)), "R": dict(_foot(*rear), pole=(-.25 + max(0, py) * .006, .1, 1))},
                 arms={"L": arms[0], "R": arms[1]})
        out.append((name, b))
    return out
