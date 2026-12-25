"""A neutral side-view human: measured proportions, joint angles in, joint positions out.

Lengths are fractions of standing height. The figure faces right; x grows forward, y grows up.
Angles in degrees:
  lean       trunk from vertical, + forward
  head       head relative to the trunk, + looking down
  thigh      from vertical, + forward
  knee       0 = straight, + bends
  ankle      0 = foot at a right angle to the shin, + toes up
  shoulder   upper arm relative to the trunk, 0 = hanging, + forward
  elbow      0 = straight, + bends
Limb angles come in pairs: (near, far). "rise" is the height of the lowest point above the ground.
The hip angle of anatomy tables is thigh + lean.
"""
import math

# de Leva 1996, female and male averaged, joint centre to joint centre
UPPER_ARM, FOREARM = 0.160, 0.153
THIGH, SHANK = 0.227, 0.249
TRUNK = 0.305
# Textbook values, not looked up: hand length, neck and head, and where the ankle sits in the foot
HAND, HEAD_R, NECK = 0.100, 0.065, 0.045
ANKLE_UP, HEEL_BACK, BALL_FWD, TOE_FWD = 0.039, 0.035, 0.070, 0.105

# (joint's own range), degrees. CDC means for ages 20-44, except shoulder extension and head (textbook).
LIMITS = {"hip": (-18, 132), "knee": (0, 140), "ankle": (-58, 25), "shoulder": (-60, 170), "elbow": (0, 147),
          "head": (-60, 60)}
MASS = {"head": .068, "trunk": .430, "upper_arm": .026, "forearm": .021, "thigh": .145, "shank": .059}


def _down(angle, length):          # a segment hanging down, swung forward by angle
    a = math.radians(angle)
    return length * math.sin(a), -length * math.cos(a)


def _add(p, v):
    return p[0] + v[0], p[1] + v[1]


def _mix(a, b, t):
    return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t


def joints(p):
    lean = p.get("lean", 0)
    j = {"hip": (0.0, 0.0), "shoulder": _down(180 - lean, TRUNK * 0.94), "neck": _down(180 - lean, TRUNK)}
    j["head"] = _add(j["neck"], _down(180 - lean - p.get("head", 0), NECK + HEAD_R))
    for i, s in enumerate(("near", "far")):
        thigh, shin = p["thigh"][i], p["thigh"][i] - p["knee"][i]
        j[f"knee_{s}"] = _down(thigh, THIGH)
        j[f"ankle_{s}"] = _add(j[f"knee_{s}"], _down(shin, SHANK))
        pitch = shin + p["ankle"][i]                       # 0 = sole level
        c, d = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
        for name, fx, fy in (("heel", -HEEL_BACK, -ANKLE_UP), ("ball", BALL_FWD, -ANKLE_UP), ("toe", TOE_FWD, -ANKLE_UP)):
            if name == "toe" and pitch < 0:                # toes stay on the ground while the heel lifts
                b = j[f"ball_{s}"]
                j[f"toe_{s}"] = (b[0] + (TOE_FWD - BALL_FWD), b[1])
                continue
            j[f"{name}_{s}"] = _add(j[f"ankle_{s}"], (fx * c - fy * d, fx * d + fy * c))
        arm = p["shoulder"][i] - lean
        j[f"elbow_{s}"] = _add(j["shoulder"], _down(arm, UPPER_ARM))
        j[f"wrist_{s}"] = _add(j[f"elbow_{s}"], _down(arm + p["elbow"][i], FOREARM))
        j[f"hand_{s}"] = _add(j[f"wrist_{s}"], _down(arm + p["elbow"][i], HAND * 0.6))
    low = min([y for _, y in j.values()] + [j["head"][1] - HEAD_R])
    dy = p.get("rise", 0) - low
    return {k: (x, y + dy) for k, (x, y) in j.items()}


def mass_centre(j):
    parts = [(MASS["head"], j["head"]), (MASS["trunk"], _mix(j["hip"], j["neck"], .55))]
    for s in ("near", "far"):
        parts += [(MASS["upper_arm"], _mix(j["shoulder"], j[f"elbow_{s}"], .58)),
                  (MASS["forearm"], _mix(j[f"elbow_{s}"], j[f"wrist_{s}"], .68)),
                  (MASS["thigh"], _mix(j["hip"], j[f"knee_{s}"], .39)),
                  (MASS["shank"], _mix(j[f"knee_{s}"], j[f"ankle_{s}"], .60))]
    total = sum(m for m, _ in parts)
    return tuple(sum(m * q[i] for m, q in parts) / total for i in (0, 1))
