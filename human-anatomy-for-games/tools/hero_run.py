"""The hero in pursuit: a sprint built on the study, then exaggerated on purpose.

From the study:  foot down about a quarter of the cycle, landing on the front of the foot, knee folding past 105 (07, S3);
                 body lowest in support, highest in flight (07); hips and chest turning opposite ways (07);
                 joint ranges (02); brows down, eyes fixed (06).
Exaggerated:     trunk lean, knee drive, arm swing and height of the flight.
The planted foot is fixed to the ground and the leg solved from it, as in run_cycle.py.
"""
import math

import numpy as np

from mannequin import ANKLE_UP, HIP_X, SHANK, THIGH, Body, V, rot
from run_cycle import BALL, HEEL, STATURE, TAU, TIP, arm, deg, ease, rad

SPEED, CYCLE, STANCE = 6.5, .52, .255
STRIDE = SPEED * CYCLE / STATURE
FIT = dict(ball0=.234, height=.484, bounce=.026, low=.11)
ARM = dict(peak=.31, curl=.88, shoulder=1, mid=14, amp=52, fold=95, fold_amp=22, turn=33)
# the leg in the air: share of the swing, thigh, knee, ankle
SWING = np.array([(.13, -25, 58, -26), (.28, -3, 108, -14), (.42, 30, 127, 2), (.55, 60, 114, 10), (.67, 77, 90, 12),
                  (.79, 72, 56, 10), (.90, 50, 30, 2)], float)


def height(p):
    return FIT["height"] - FIT["bounce"] * math.cos(2 * TAU * (p - FIT["low"]))


def pelvis(p, lean=24):
    return rot(13 * math.cos(TAU * (p - .76)), lean, 6 * math.cos(TAU * (p - .11)))


def _planted(p):
    u = p / STANCE
    pitch = -11 + 7 * ease(u / .35) - 60 * ease((u - .38) / .66)       # front of the foot, heel almost down, push
    bend = min(-pitch, 40)
    c, s = math.cos(rad(pitch)), math.sin(rad(pitch))
    bz, by = BALL * c + ANKLE_UP * s, BALL * s - ANKLE_UP * c
    ball, q, d = FIT["ball0"] - STRIDE * p, rad(pitch + bend), TIP - BALL
    return ball + d - d * math.cos(q) - bz, -d * math.sin(q) - by, pitch, bend


def _hip(phase, x):
    h = pelvis(phase) @ V(HIP_X * x, 0, 0)
    return h[2], height(phase) + h[1]


def _stance(p, x):
    z, y, pitch, _ = _planted(p)
    hz, hy = _hip(p if x < 0 else p + .5, x)
    dz, dy = z - hz, hy - y
    n = min(math.hypot(dz, dy), (THIGH + SHANK) * .9995)
    knee = 180 - deg(math.acos(np.clip((THIGH ** 2 + SHANK ** 2 - n * n) / (2 * THIGH * SHANK), -1, 1)))
    thigh = deg(math.atan2(dz, dy)) + deg(math.acos(np.clip((THIGH ** 2 + n * n - SHANK ** 2) / (2 * THIGH * n), -1, 1)))
    return np.array([thigh, knee, pitch - thigh + knee])


_cache = {}


def leg_angles(p, x=-1):
    p %= 1
    if p <= STANCE:
        return _stance(p, x)
    if x not in _cache:
        e, f = .004, lambda q: _stance(q, x)
        t = np.r_[STANCE, STANCE + SWING[:, 0] * (1 - STANCE), 1.0]
        y = np.vstack([f(STANCE), SWING[:, 1:], f(0.0)])
        s0, s1 = (f(STANCE) - f(STANCE - e)) / e * V(.3, -.2, .3), (f(e) - f(0.0)) / e * .6
        n, h = len(t), np.diff(t)
        A, r = np.zeros((n, n)), np.zeros((n, 3))
        A[0, :2], r[0] = (2 * h[0], h[0]), 6 * ((y[1] - y[0]) / h[0] - s0)
        A[-1, -2:], r[-1] = (h[-1], 2 * h[-1]), 6 * (s1 - (y[-1] - y[-2]) / h[-1])
        for i in range(1, n - 1):
            A[i, i - 1:i + 2] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]
            r[i] = 6 * ((y[i + 1] - y[i]) / h[i] - (y[i] - y[i - 1]) / h[i - 1])
        _cache[x] = t, y, h, np.linalg.solve(A, r)
    t, y, h, m = _cache[x]
    i = min(max(int(np.searchsorted(t, p, "right")) - 1, 0), len(t) - 2)
    a, b, H = p - t[i], t[i + 1] - p, h[i]
    return (m[i] * b ** 3 + m[i + 1] * a ** 3) / (6 * H) + (y[i] / H - m[i] * H / 6) * b + (y[i + 1] / H - m[i + 1] * H / 6) * a


def run(phase):
    """phase 0 = the right foot lands."""
    Rp = pelvis(phase)
    a = math.cos(TAU * (phase - .79))                                   # + when the right knee drives
    press = math.cos(2 * TAU * (phase - .13))                           # + in support, - in flight
    Rc = rot(-21 * a, 43 + 3 * press, -5 * math.cos(TAU * (phase - .13)))
    head = rot(-2 * a, 17 + 1.5 * press, 0)                             # goes with the chest, eyes still on the target
    legs, arms = {}, {}
    for s, x in (("R", -1), ("L", 1)):
        p = (phase + (0 if x < 0 else .5)) % 1
        th, kn, an = leg_angles(p, x)
        hz, hy = _hip(phase, x)
        kz, ky = hz + THIGH * math.sin(rad(th)), hy - THIGH * math.cos(rad(th))
        az, ay = kz + SHANK * math.sin(rad(th - kn)), ky - SHANK * math.cos(rad(th - kn))
        pitch = th - kn + an
        top = _planted(STANCE)[3]
        bend = _planted(p)[3] if p <= STANCE else top * (1 - ease((p - STANCE) / .10)) + 11 * ease((p - .93) / .07)
        air = ease((p - STANCE) / .2) * (1 - ease((p - .82) / .18)) if p > STANCE else 0
        legs[s] = dict(ankle=((.022 + .026 * air) * x, ay, az), pole=(.08 * x, 0, 1), foot=rot(4 * x, -pitch), toe=rot(4 * x, -(pitch + bend)))
        arms[s] = arm(p, x, Rc, ARM)
    b = Body((0, height(phase), 0), Rp, Rc, head, legs, arms)
    b.face = "determined"
    return b
