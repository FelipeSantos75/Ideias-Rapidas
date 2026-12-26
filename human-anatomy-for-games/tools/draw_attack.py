"""Draws the two-weapon combo: animation, sprite sheet with a data file, and the plate of key drawings. Output: ../sprites and ../images."""
import json
import math
import subprocess
import sys

import cairocffi as cairo
import numpy as np
from PIL import Image
from shapely.geometry import Point
from shapely.ops import unary_union

import dual_attack as D
from draw_run import IMG, OUT, TONES, label
from mannequin import Figure, Pen, V, View, draw_volumes

YAW = 74
FRONT = {16}                                                                # only the turned back lets a mark cross the body: face and hands stay clear
PALE, BLUE, EDGE = (.90, .96, 1.0), (.50, .74, 1.0), (.10, .30, .78)
RIG = dict(figure=Figure, prop=D.PROP, weapon=1.0)


def body(i, rig):
    b = D.pose(0, rig["prop"], i)
    f = rig["figure"](b)
    f.held = {s: D.cleaver(b, s, f.hand(s)["at"], rig["weapon"]) for s in "LR"}
    return f


def cutting(i):
    c = D.KEYS[i]["cut"]
    return "LR" if c == "both" else c


def mark(c, v, i, rig, front, fade=1.0, behind=False):
    """The path of a blade: a crescent, wide at the blade and thin at the tail, plus ghosts of the blade in the fast cuts."""
    trunk = v.depth(D.pose(0, rig["prop"], i).N)
    for s in cutting(i):
        cl = D.sweep(i, s, rig["prop"], 30, rig["weapon"])
        far = [v.depth(q["tip"]) - trunk > 0 and i in FRONT and not behind for q in cl]
        tip, root = np.array([q["tip"] for q in cl]), np.array([q["root"] for q in cl])
        tip = tip + (tip - root) * .22                                      # the mark reaches a little further than the steel
        u = np.linspace(0, 1, len(cl))
        lo = (1 - fade) * .45
        w = np.clip((u - lo) / (1 - lo), 0, 1) ** .6 * (.35 + .65 * fade)
        band = lambda q: v(tip + (root - tip) * (w * q)[:, None])[0]
        A, M_, B = band(0), band(.42), band(1.0)
        for X, Y, col, al in ((M_, B, PALE, .88), (A, M_, BLUE, .95)):
            for k in range(len(cl) - 1):
                if far[k] != front or u[k] < lo:
                    continue
                c.set_source_rgba(*col, al * fade * min(1, .45 + u[k]))
                c.new_path()
                [c.line_to(*p) for p in (X[k], X[k + 1], Y[k + 1], Y[k])]
                c.close_path()
                c.fill()
        for k in range(len(cl) - 1):
            if far[k] == front and u[k] >= lo:
                c.set_source_rgba(*EDGE, .95 * fade)
                c.set_line_width(max(4.2 * u[k + 1], .8) * v.s / 440)
                c.move_to(*A[k])
                c.line_to(*A[k + 1])
                c.stroke()
        if fade == 1 and D.KEYS[i]["name"].startswith("cut"):
            for g, al in ((.50, .35), (.74, .60)):
                q = int(g * (len(cl) - 1))
                if far[q] == front:
                    P = v(np.array(cl[q]["blade"]))[0]
                    c.new_path()
                    [c.line_to(*p) for p in P]
                    c.close_path()
                    c.set_source_rgba(.93, .96, 1, al)
                    c.fill_preserve()
                    c.set_source_rgba(.20, .28, .45, al)
                    c.set_line_width(1.6 * v.s / 440)
                    c.stroke()


PUFF = [(-.10, .35, .8), (-.045, .7, 1.0), (.02, .8, .9), (.075, .4, .7), (.12, .15, .5)]
DUST = {3: (-.150, -1, 1.0), 6: (1.230, 1, .7), 13: (1.940, 1, .7), 15: (1.920, -1, 1.1), 20: (2.080, 0, 1.7)}   # drawing: place, way, size


def dust(c, v, t, prop):
    for i, (z, way, size) in DUST.items():
        age = (t - D.T[i]) / .34
        if not .1 <= age < 1:
            continue
        open_, thin = 1 - (1 - age) ** 2.4, 1 - .6 * max(0, age - .3) / .7
        parts = []
        for side in ((way,) if way else (-1, 1)):
            for a, h, m in PUFF:
                rad = (.024 + .036 * m * open_) * math.sqrt(thin) * size ** .5
                at = z * prop["leg"] + (a + .16 * side * open_) * size
                parts.append(Point(*v(V(-.02, rad * .8 + .08 * h * open_, at))[0][0]).buffer(rad * v.s))
        g = unary_union(parts)
        for g in getattr(g, "geoms", [g]):
            c.new_path()
            [c.line_to(*p) for p in g.exterior.coords]
            c.close_path()
            c.set_source_rgba(.985, .987, .992, .95)
            c.fill_preserve()
            c.set_source_rgb(.66, .70, .77)
            c.set_line_width(2)
            c.stroke()


def stage(c, v, z0, W, H, prop, t, floor=True):
    c.set_source_rgb(.965, .97, .98)
    c.paint()
    tile = D.TRAVEL * prop["leg"] / 8
    for k in range(-14, 26):
        for a, b, col in ((0, .5, (.89, .905, .93)), (.5, 1, (.93, .94, .957))):
            P = v([V(x, 0, (k + q) * tile) for x, q in ((-.34, a), (.34, a), (.34, b), (-.34, b))])[0]
            c.set_source_rgb(*col)
            c.new_path()
            [c.line_to(*p) for p in P]
            c.fill()


def camera(t, prop):
    """Follows the body softly; starts and ends in the same place on the body, so the loop closes."""
    lead = [0, 0, .02, .10, .38, .72, .95, 1.04, 1.10, 1.14, 1.22, 1.30, 1.42, 1.54, 1.66, 1.74, 1.80, 1.86, 1.92, 1.96, 1.985, 2.01, 2.02]
    return D.curve(list(D.T) + [D.LENGTH], [[x] for x in lead])(t)[0] * prop["leg"]


def frame(t, rig, W, H, scale, tilt=5, ground=None, w=1.15):
    i = min(int(np.searchsorted(D.T, t + 1e-6, "right")) - 1, len(D.T) - 1)
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(s)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    v = View(YAW, tilt, scale, 0, ground or H - 80)
    v.cx = W * .47 - v(V(0, 0, camera(t, rig["prop"])))[0][0][0]
    stage(c, v, 0, W, H, rig["prop"], t)
    f = body(i, rig)
    up = min(max((f.b.P[1] - .45 * rig["prop"]["leg"]) / .4, 0), 1)
    c.set_source_rgba(.25, .29, .38, .22 - .10 * up)
    c.new_path()
    [c.line_to(*p) for p in v([V(.15 * math.cos(a) * (1 - .3 * up), 0, f.b.P[2] + .02 + .30 * math.sin(a) * (1 - .3 * up)) for a in np.linspace(0, 6.283, 60)])[0]]
    c.fill()
    if D.KEYS[i]["name"] in ("rush", "launch"):                             # air rushing past
        rng = np.random.default_rng(i)
        for _ in range(16):
            y, z, L = .10 + .85 * rng.random(), f.b.P[2] - .95 + .75 * rng.random(), .25 + .5 * rng.random()
            a, b = v([V(.1, y, z), V(.1, y, z + L)])[0]
            c.set_source_rgba(.50, .58, .72, .55)
            c.set_line_width(1.5 + 2.5 * rng.random())
            c.move_to(*a)
            c.line_to(*b)
            c.stroke()
    dust(c, v, t, rig["prop"])
    old = i - 1 if i and i - 1 not in (18, 20) and cutting(i - 1) and t - D.T[i] < .09 else None        # the mark stays after the arm has moved on
    if old:
        mark(c, v, old, rig, False, .45, i not in FRONT)
    now = 1 - .75 * min(max((t - D.T[i] - .06) / .10, 0), 1)                  # in a held drawing the mark thins out
    if cutting(i):
        mark(c, v, i, rig, False, now)
    draw_volumes(Pen(c, v, w, TONES), f)
    if old:
        mark(c, v, old, rig, True, .45, i not in FRONT)
    if cutting(i):
        mark(c, v, i, rig, True, now)
    return np.ndarray((H, W, 4), np.uint8, bytes(s.get_data()))[:, :, 2::-1].copy()


def movie(path, rig, W=1080, H=960, scale=535, fps=50, slow=2.5, **kw):
    """Three rounds at real speed, then one slowed down. Written as an mp4 and as a real-speed gif."""
    n = round(D.LENGTH * fps)
    F = [frame(k / fps, rig, W, H, scale, **kw) for k in range(n)]
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                          "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-movflags", "+faststart", path + ".mp4"], stdin=subprocess.PIPE)
    for r in range(3):
        [p.stdin.write(f.tobytes()) for f in F]
    for k in range(int(n * slow)):
        p.stdin.write(F[int(k / slow)].tobytes())
    p.stdin.close()
    p.wait()
    keep, ms = [], []
    for f in F:                                                             # equal neighbours become one longer frame
        if keep and np.array_equal(keep[-1], f):
            ms[-1] += 1000 // fps
        else:
            keep.append(f)
            ms.append(1000 // fps)
    im = [Image.fromarray(f) for f in keep]
    pal = Image.new("RGB", (W, H * 4))
    [pal.paste(im[int(q * (len(im) - 1))], (0, H * j)) for j, q in enumerate((0, .35, .6, .8))]
    pal = pal.quantize(180, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    g = [x.quantize(palette=pal, dither=Image.Dither.NONE) for x in im]
    g[0].save(path + ".gif", save_all=True, append_images=g[1:], duration=ms, loop=0, optimize=False, disposal=1)
    return F


def cell(c, i, x, g, scale, rig, marks=True, w=1.0, tilt=0, clip=None):
    v = View(YAW, tilt, scale, 0, g)
    f = body(i, rig)
    v.cx = x - v(V(0, 0, f.b.P[2]))[0][0][0]
    c.save()
    if clip:
        c.rectangle(*clip)
        c.clip()
    if marks and cutting(i):
        mark(c, v, i, rig, False)
    draw_volumes(Pen(c, v, w, TONES), f)
    if marks and cutting(i):
        mark(c, v, i, rig, True)
    c.restore()
    return f


def sheet(name, rig=RIG, CELL=640, SCALE=360, GROUND=604, cols=6, marks=True):
    n = len(D.KEYS)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, CELL * cols, CELL * -(-n // cols))
    fr = []
    k = SCALE * math.sin(math.radians(YAW))
    for i in range(n):
        x, y = CELL * (i % cols), CELL * (i // cols)
        f = cell(cairo.Context(s), i, x + CELL / 2, y + GROUND, SCALE, rig, marks, .85, clip=(x, y, CELL, CELL))
        fr.append(dict(index=i, pose=D.KEYS[i]["name"], x=x, y=y, w=CELL, h=CELL, duration_ms=D.KEYS[i]["ms"], root_x_px=round(f.b.P[2] * k, 1), cutting=cutting(i)))
    s.write_to_png(f"{OUT}/{name}.png")
    json.dump(dict(image=name + ".png", animation="dual_attack", loop=False, columns=cols, cell=[CELL, CELL], pivot_px=[CELL // 2, GROUND],
                   pivot_note="on the ground, under the pelvis; move the character by root_x_px, jump height is already drawn", facing="right",
                   figure_height_px=round(.994 * SCALE), seconds=D.LENGTH, travel_px=round(D.TRAVEL * rig["prop"]["leg"] * k, 1), frames=fr),
              open(f"{OUT}/{name}.json", "w"), indent=1)


PLATE = [(0, "Guard", "one high, one low"), (2, "Coil", "small and held"), (5, "Rush", "shoulder first"), (7, "Cut 1", "we see the back"),
         (9, "Cut 2", "we see the chest"), (11, "Cut 3", "back again, other foot"), (13, "Cut 4", "chest, drops low"), (14, "Deep coil", "both blades hidden"),
         (16, "Spin", "arms open"), (18, "Hit", "one long line, held"), (19, "Falls", "both blades loaded"), (20, "Landing", "all the weight, held")]


def plate(path, rig=RIG, scale=400):
    cw, ch = 640, 800
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, cw * 4, ch * 3)
    c = cairo.Context(s)
    c.set_source_rgb(1, 1, 1)
    c.paint()
    for j, (i, a, b) in enumerate(PLATE):
        x, y = cw * (j % 4), ch * (j // 4)
        g = y + 690
        c.set_source_rgb(.80, .82, .86)
        c.set_line_width(2)
        c.move_to(x + 30, g)
        c.line_to(x + cw - 30, g)
        c.stroke()
        cell(c, i, x + cw / 2 - (30 if 5 <= i <= 13 else 0), g - (0 if i not in (16, 18, 19) else 0), scale, rig, True, 1.1, clip=(x, y, cw, ch))
        label(c, x + cw / 2, y + 736, f"{j + 1}. {a}", 30, True)
        label(c, x + cw / 2, y + 772, b, 24)
    s.write_to_png(path)


if __name__ == "__main__":
    plate(f"{IMG}/plate_dual_attack.png")
    sheet("dual_attack_side_22")
    movie(f"{IMG}/dual_attack", RIG)
