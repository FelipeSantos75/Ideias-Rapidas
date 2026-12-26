"""A continuous run for the construction mannequin, sampled at any phase.

What comes from the study:
  speed 3.2 m/s, foot on the ground 39% of the cycle, knee about 45 in support, 25 at push-off, 90 in swing  (07, S3)
  leg angles while the foot is in the air: data/reference_cycles.json                                        (11)
  body lowest in support, highest in flight                                                                  (07)
  bone lengths (01), forearms and collarbones (02), hips and chest turning opposite ways (07)
A planted foot is fixed to the ground and the leg is solved from it, so it cannot slide at any frame rate.
Pelvis, chest and arm amplitudes are drawing choices.
"""
import json
import math
import os

import numpy as np

from mannequin import ANKLE_UP, HIP_X, SHANK, THIGH, Body, V, rot

SPEED, STATURE, CYCLE, STANCE = 3.2, 1.74, .68, .39
STRIDE = SPEED * CYCLE / STATURE                 # body heights travelled in one cycle
BALL, TIP, HEEL = .074, .108, -.036              # along the sole, from the ankle
ARM = dict(peak=.36, curl=None, shoulder=.6, mid=-3, amp=39, fold=96, fold_amp=22, turn=29)     # an easy swing: smaller than the hero run
FIT = dict(ball0=.237, height=.480, bounce=.0125, low=.18)      # chosen by comparing knee and thigh with the study
rad, deg, TAU = math.radians, math.degrees, 2 * math.pi

_f = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "reference_cycles.json")))["cycles"]["run"]["frames"]
_T = np.array([.0625 + .125 * i for i in range(8)])
_K = np.array([[p["thigh"][0], p["knee"][0], p["ankle"][0]] for p in _f], float)


def _spline(t, y):
    """Smooth closed curve through the reference values."""
    n, h = len(t), t[1] - t[0]
    A = np.zeros((n, n))
    for i in range(n):
        A[i, i], A[i, i - 1], A[i, (i + 1) % n] = 4, 1, 1
    m = np.linalg.solve(A, 6 * (np.roll(y, -1, 0) - 2 * y + np.roll(y, 1, 0)) / h ** 2)

    def at(p):
        u = ((p - t[0]) % 1) / h
        i = int(u) % n
        a, b, j = (u - int(u)) * h, (1 - u + int(u)) * h, (i + 1) % n
        return (m[i] * b ** 3 + m[j] * a ** 3) / (6 * h) + (y[i] / h - m[i] * h / 6) * b + (y[j] / h - m[j] * h / 6) * a
    return at


reference = _spline(_T, _K)
ease = lambda u: (lambda q: q * q * (3 - 2 * q))(min(max(u, 0), 1))


def clear(p):
    """The reference was fitted on eight drawings; between them the swinging toe came too close to the floor.
    A little more knee and a lifted foot as it passes forward."""
    k = math.exp(-((p - .80) / .09) ** 2)
    return np.array([3 * k, 9 * k, 13 * k])


def height(p):
    """Pelvis height. Two bounces per cycle, lowest while a foot carries the body."""
    return FIT["height"] - FIT["bounce"] * math.cos(2 * TAU * (p - FIT["low"]))


def pelvis(p):
    a = math.cos(TAU * (p - .88))                # +1 when the right knee leads
    return rot(9 * a, 12, 4.5 * math.cos(TAU * (p - .17)))


def _sole(p):
    """Pitch of the foot on the ground (+ toes up) and bend of the toes."""
    pitch = 9 * (1 - ease(p / .055)) if p < .055 else -58 * ease((p - .15) / (STANCE + .035 - .15))
    return pitch, min(max(-pitch, 0), 38)


def _planted(p):
    """Ankle height and forward position with the foot fixed to the ground."""
    pitch, bend = _sole(p)
    c, s = math.cos(rad(pitch)), math.sin(rad(pitch))
    at = lambda z, y: (z * c - y * s, z * s + y * c)                 # sole point relative to the ankle
    ball = FIT["ball0"] - STRIDE * p
    if pitch >= 0:                                                   # rolling on the heel
        hz, hy = at(HEEL, -ANKLE_UP)
        return ball - BALL + HEEL - hz, -hy, pitch, bend
    bz, by = at(BALL, -ANKLE_UP)
    q = rad(pitch + bend)                                            # toes lift last: roll over their tip
    d = TIP - BALL
    return ball + d - d * math.cos(q) - bz, -d * math.sin(q) - by, pitch, bend


def _hip(p, x):
    h = pelvis(p) @ V(HIP_X * x, 0, 0)
    return h[2], height(p) + h[1]


def _stance_angles(p, x, phase):
    z, y, pitch, _ = _planted(p)
    hz, hy = _hip(phase, x)
    dz, dy = z - hz, hy - y
    n = min(math.hypot(dz, dy), (THIGH + SHANK) * .9995)
    knee = 180 - deg(math.acos(np.clip((THIGH ** 2 + SHANK ** 2 - n * n) / (2 * THIGH * SHANK), -1, 1)))
    thigh = deg(math.atan2(dz, dy)) + deg(math.acos(np.clip((THIGH ** 2 + n * n - SHANK ** 2) / (2 * THIGH * n), -1, 1)))
    return np.array([thigh, knee, pitch - thigh + knee])


def leg_angles(p, x=-1):
    """Thigh, knee, ankle of one leg at its own phase p (0 = landing). x: -1 right, 1 left."""
    p %= 1
    ph = lambda q: q if x < 0 else q + .5                            # phase of the whole body
    if p <= STANCE:
        return _stance_angles(p, x, ph(p))
    out = _swing(x)(p)
    out[1] = max(out[1], 4)
    return out


_cache = {}


def _swing(x):
    """The leg in the air: through the study's angles, joined without a jerk to the planted leg at both ends."""
    if x not in _cache:
        ph = lambda q: q if x < 0 else q + .5
        f = lambda q: _stance_angles(q, x, ph(q))
        e = .006
        mid = np.array([.585, .635, .6875, .75, .8125, .875, .925])
        t = np.r_[STANCE, mid, 1.0]
        y = np.vstack([f(STANCE), [reference(q) + clear(q) for q in mid], f(0.0)])
        end = (f(STANCE) - f(STANCE - e)) / e * V(.25, -.15, .3)     # the push ends, so the leg stops extending
        slope = end, (f(e) - f(0.0)) / e
        n, h = len(t), np.diff(t)
        A, r = np.zeros((n, n)), np.zeros((n, 3))
        A[0, :2], r[0] = (2 * h[0], h[0]), 6 * ((y[1] - y[0]) / h[0] - slope[0])
        A[-1, -2:], r[-1] = (h[-1], 2 * h[-1]), 6 * (slope[1] - (y[-1] - y[-2]) / h[-1])
        for i in range(1, n - 1):
            A[i, i - 1:i + 2] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]
            r[i] = 6 * ((y[i + 1] - y[i]) / h[i] - (y[i] - y[i - 1]) / h[i - 1])
        m = np.linalg.solve(A, r)

        def at(p):
            i = min(max(int(np.searchsorted(t, p, "right")) - 1, 0), n - 2)
            a, b, H = p - t[i], t[i + 1] - p, h[i]
            return (m[i] * b ** 3 + m[i + 1] * a ** 3) / (6 * H) + (y[i] / H - m[i] * H / 6) * b + (y[i + 1] / H - m[i + 1] * H / 6) * a
        _cache[x] = at
    return _cache[x]


def arm(p, x, Rc, how):
    """Not a pendulum in one plane. Coming forward, the upper arm also turns inward, so the forearm folds across and the
    fist arrives in front of the breastbone. Going back it unrolls and the hand passes beside the hip.
    The forearm follows the upper arm a little late, so the fist draws a loop, not a line."""
    c, late = math.cos(TAU * (p - how["peak"])), math.cos(TAU * (p - how["peak"] - .035))     # forward while the other knee drives
    swing = rad(how["mid"] + how["amp"] * c)
    fold = rad(how["fold"] + how["fold_amp"] * late)
    turn = rad(how["turn"] * ease((late + .75) / 1.75))
    away = .16 - .07 * c                                                # the elbow opens behind, closes in front
    fwd, inn = V(0, 0, 1), V(-x, 0, 0)
    u = V(away * x, -math.cos(swing), math.sin(swing))
    u /= np.linalg.norm(u)
    f = fwd * math.cos(swing) + V(0, 1, 0) * math.sin(swing)
    f -= u * (f @ u)
    f /= np.linalg.norm(f)
    m = inn - u * (inn @ u) - f * (inn @ f)
    m /= np.linalg.norm(m)
    side = f * math.cos(turn) + m * math.sin(turn)
    palm = m * math.cos(turn) - f * math.sin(turn)                      # the hand turns with the forearm: palm to the chest
    return dict(upper=Rc @ u, fore=Rc @ (u * math.cos(fold) + side * math.sin(fold)), palm=tuple(Rc @ palm), curl=how["curl"],
                shrug=tuple(how["shoulder"] * V(-.006 * x * max(c, 0), .004 * c, .014 * c)))      # the shoulder itself goes along


def run(phase):
    """Body at a phase of the cycle. 0 = the right foot lands; the left does the same half a cycle later."""
    P = (0, height(phase), 0)
    Rp = pelvis(phase)
    a = math.cos(TAU * (phase - .91))
    Rc = rot(-15 * a, 14 + 1.5 * math.cos(2 * TAU * (phase - .2)), -2.5 * math.cos(TAU * (phase - .19)))
    legs, arms = {}, {}
    for s, x in (("R", -1), ("L", 1)):
        p = (phase + (0 if x < 0 else .5)) % 1
        th, kn, an = leg_angles(p, x)
        hz, hy = _hip(phase, x)
        kz, ky = hz + THIGH * math.sin(rad(th)), hy - THIGH * math.cos(rad(th))
        az, ay = kz + SHANK * math.sin(rad(th - kn)), ky - SHANK * math.cos(rad(th - kn))
        pitch = th - kn + an
        bend = _sole(p)[1] if p <= STANCE else _sole(STANCE)[1] * (1 - ease((p - STANCE) / .12))
        air = ease((p - STANCE) / .2) * (1 - ease((p - .8) / .2)) if p > STANCE else 0
        yaw = 5 * x
        legs[s] = dict(ankle=((.030 + .016 * air) * x, ay, az), pole=(.06 * x, 0, 1),
                       foot=rot(yaw, -pitch), toe=rot(yaw, -(pitch + bend)))
        arms[s] = arm(p, x, Rc, ARM)
    return Body(P, Rp, Rc, rot(-1.5 * a, 3, 0), legs, arms)


if __name__ == "__main__":
    for q in np.arange(0, 1, .0625):
        print(f"{q:.3f}", leg_angles(q).round(), reference(q).round(), "hip", round(height(q), 3))
