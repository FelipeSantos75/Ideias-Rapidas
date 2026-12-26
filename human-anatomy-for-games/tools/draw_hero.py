"""Draws the hero in pursuit: clean sprite sheets, labelled preview, and two looping scenes. Output: ../sprites and ../images."""
import math

import cairocffi as cairo
import numpy as np
from PIL import Image
from shapely.geometry import Point
from shapely.ops import unary_union

import hero_run as H
from check3d import mass_centre
from check_run import fist
from draw_run import IMG, TONES, figure, label, preview, sheet
from mannequin import ANKLE_UP, Figure, Pen, V, View, draw_volumes

NAMES = ["landing", "support", "push-off", "flight"]
rng = np.random.default_rng(7)
STREAKS = [(.45 + .5 * rng.random(), .16 + 1.05 * rng.random(), H.STRIDE * rng.random(), .16 + .34 * rng.random(), 1.2 + 2.2 * rng.random())
           for _ in range(26)]
PUFFS = [(-.105, .30, .72), (-.060, .62, .95), (-.010, .80, 1.0), (.045, .50, .80), (.088, .22, .55), (-.030, .20, .80)]    # along, up, size


def poly(c, P, col):
    c.set_source_rgba(*col)
    c.move_to(*P[0])
    [c.line_to(*p) for p in P[1:]]
    c.fill()


def dust(c, v, q, x):
    """One cloud per push-off. It stays with the ground, so it is left behind, opens fast and thins out."""
    p0 = H.STANCE - .01
    age = ((q + (0 if x < 0 else .5)) - p0) % 1
    if not .02 < age < .60:
        return
    u = age / .60
    open_, thin = 1 - (1 - u) ** 2.6, 1 - max(0, u - .35) / .65
    z = H.FIT["ball0"] + .02 - H.STRIDE * (p0 + age)
    parts = []
    for a, h, m in PUFFS:
        rad = (.012 + .042 * m * open_) * math.sqrt(thin)
        parts.append(Point(*np.ravel(v(V(.022 * x, rad * .8 + .085 * h * open_, z + a * (.35 + 1.1 * open_)))[0])).buffer(rad * v.s))
    g = unary_union(parts)
    for g in getattr(g, "geoms", [g]):
        c.new_path()
        for k, p in enumerate(g.exterior.coords):
            (c.line_to if k else c.move_to)(*p)
        c.close_path()
        c.set_source_rgb(.985, .987, .992)
        c.fill_preserve()
        c.set_source_rgb(.66, .70, .77)
        c.set_line_width(2.2)
        c.stroke()


def scene(name, yaw, tilt, x0, scale, ground, n=26, W=1100, HH=820, muscles=False):
    out = []
    for i in range(n):
        q = i / n
        s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, HH)
        c = cairo.Context(s)
        c.set_source_rgb(.965, .97, .98)
        c.paint()
        v = View(yaw, tilt, scale, x0, ground)
        t = H.STRIDE / 5
        for k in range(-16, 17):                                         # a whole number of tiles per cycle closes the loop
            z = (k - (q * 5) % 1) * t
            for a, b, col in ((0, .5, (.89, .905, .93, 1)), (.5, 1, (.93, .94, .957, 1))):
                poly(c, v([V(-.24, 0, z + a * t), V(.24, 0, z + a * t), V(.24, 0, z + b * t), V(-.24, 0, z + b * t)])[0], col)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for x, y, z, L, w in STREAKS:                                    # air rushing past, at ground speed
            for k in range(-3, 4):
                zz = (z - q * H.STRIDE) % H.STRIDE + k * H.STRIDE
                a, b = v([V(x, y, zz), V(x, y, zz + L)])[0]
                c.set_source_rgba(.60, .66, .76, .42)
                c.set_line_width(w)
                c.move_to(*a)
                c.line_to(*b)
                c.stroke()
        up = (H.height(q) - H.FIT["height"] + H.FIT["bounce"]) / (2 * H.FIT["bounce"])
        k = 1 - .18 * up
        poly(c, v([V(.16 * math.cos(a) * k, 0, .03 + .30 * math.sin(a) * k) for a in np.linspace(0, 6.283, 60)])[0], (.25, .29, .38, .22 - .09 * up))
        dust(c, v, q, 1)
        dust(c, v, q, -1)
        figure(c, q, yaw, tilt, scale, x0, ground, muscles, 1.3, H)
        s.write_to_png("/tmp/_f.png")
        out.append(Image.open("/tmp/_f.png").convert("RGB"))
    pal = Image.new("RGB", (W, HH * 4))
    [pal.paste(out[k], (0, HH * j)) for j, k in enumerate((0, 6, 13, 19))]
    pal = pal.quantize(220, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    g = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in out]
    g[0].save(f"{IMG}/{name}.gif", save_all=True, append_images=g[1:], duration=round(H.CYCLE * 1000 / n), loop=0, optimize=False, disposal=1)
    return out


def plate():
    """How the arm travels, from the front, and the line of the body at push-off."""
    W, HH, S = 2400, 1010, 760
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, HH)
    c = cairo.Context(s)
    c.set_source_rgb(1, 1, 1)
    c.paint()
    red, one = (.86, .30, .20), {"near": TONES["near"], "far": TONES["near"]}
    bodies = [H.run(i / 80) for i in range(81)]
    path = [fist(b.arm["R"]) - b.N for b in bodies]
    for k, (q, name) in enumerate(((.83, "1. back, beside the hip"), (.05, "2. comes in"), (.32, "3. in front of the breastbone"), (.58, "4. opens out again"))):
        x, b = 235 + 440 * k, H.run(q)
        v = View(0, 0, S, x, 830)
        c.save()
        c.rectangle(x - 218, 0, 436, 850)
        c.clip()
        draw_volumes(Pen(c, v, 1.35, one), Figure(b))
        c.restore()
        P = v(np.array([b.N + p for p in path]))[0]
        c.new_path()
        [c.line_to(*p) for p in P]
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.set_source_rgb(*red)
        c.set_line_width(4.5)
        c.stroke()
        c.arc(*np.ravel(v(fist(b.arm["R"]))[0]), 11, 0, 6.2832)
        c.fill()
        label(c, x, 930, name, 25, True)
    x, b = 2060, H.run(.25)
    v = View(90, 0, S, x, 830)
    draw_volumes(Pen(c, v, 1.35, TONES), Figure(b))
    g = b.leg["R"]
    t = g["ankle"] + g["foot"] @ V(0, -ANKLE_UP, H.BALL)
    a, h = np.ravel(v(t)[0]), np.ravel(v(b.H)[0])
    c.set_source_rgb(*red)
    c.set_line_width(4.5)
    c.move_to(*a)
    c.line_to(*(a + (h - a) * 1.16))
    c.stroke()
    c.set_dash([10, 9])
    c.set_line_width(3)
    c.move_to(*a)
    c.line_to(a[0], a[1] - 640)
    c.stroke()
    c.set_dash([])
    c.arc(*np.ravel(v(mass_centre(b))[0]), 12, 0, 6.2832)
    c.fill()
    label(c, x, 930, "Push-off: foot, weight and head on one line", 25, True)
    label(c, 895, 975, "Red line: the path of one fist, seen from the front", 24)
    label(c, x, 975, "Red dot: centre of the body weight", 24)
    s.write_to_png(f"{IMG}/plate_hero_arms_and_lean.png")


if __name__ == "__main__":
    plate()
    for view in ("side", "threequarter"):
        for n in (8, 16):
            sheet(f"hero_run_{view}_{n}", view, n, 4, False, H, 0, NAMES, "hero_run")
    sheet("hero_run_side_8_muscles", "side", 8, 4, True, H, 0, NAMES, "hero_run")
    preview("hero_run", NAMES)
    for name, *a in (("hero_run_side", 74, 4, 560, 700, 750), ("hero_run_threequarter", 42, 9, 545, 700, 700)):
        f = scene(name, *a)
        o = Image.new("RGB", (2200, 2460))
        [o.paste(f[k], (1100 * (j % 2), 820 * (j // 2))) for j, k in enumerate((0, 3, 6, 10, 16, 20))]
        o.save(f"/tmp/{name}.png")
