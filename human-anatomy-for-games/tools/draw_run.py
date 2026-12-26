"""Draws the run: sprite sheets with a data file, a labelled preview, and the looping animation. Output: ../sprites and ../images."""
import json
import math
import os

import cairocffi as cairo
import numpy as np
from PIL import Image

import run_cycle as R
from anatomy import Painter
from mannequin import Figure, Pen, View, V, draw_volumes

TONES = {"near": ((.985, .98, .965), (.86, .875, .90)), "far": ((.80, .825, .865), (.68, .71, .765))}
CELL, SCALE, GROUND = 512, 482, 494
VIEWS = {"side": (74, 0), "threequarter": (45, 0)}
NAMES = ["landing", "support", "push-off", "flight"]
OFFSET = .0625                       # so that one drawing falls in each flight (chapter 11)
OUT, IMG = "../sprites", "../images"


def figure(ctx, q, yaw, pitch, scale, x, ground, muscles=False, w=1.0, M=R):
    draw_volumes(Pen(ctx, View(yaw, pitch, scale, x, ground), w, TONES), Figure(M.run(q)), Painter(.80) if muscles else None)


def sheet(name, view, n, cols, muscles=False, M=R, offset=OFFSET, names=NAMES, title="run"):
    rows = math.ceil(n / cols)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, CELL * cols, CELL * rows)
    frames = []
    for i in range(n):
        q = (offset + i / n) % 1
        cx, cy = CELL * (i % cols), CELL * (i // cols)
        c = cairo.Context(s)
        c.rectangle(cx, cy, CELL, CELL)
        c.clip()
        figure(c, q, *VIEWS[view], SCALE, cx + CELL / 2, cy + GROUND, muscles, .95, M)
        frames.append(dict(index=i, x=cx, y=cy, w=CELL, h=CELL, duration_ms=round(M.CYCLE * 1000 / n, 1), phase=round(q, 4),
                           **({"pose": names[i % 4] + (", near foot" if i < 4 else ", far foot")} if n == 8 else {})))
    s.write_to_png(f"{OUT}/{name}.png")
    k = M.STRIDE / M.CYCLE
    json.dump(dict(image=f"{name}.png", animation=title, loop=True, columns=cols, rows=rows, cell=[CELL, CELL],
                   pivot_px=[CELL // 2, GROUND], pivot_note="on the ground, under the pelvis", facing="right",
                   figure_height_px=round(.994 * SCALE), cycle_seconds=M.CYCLE, fps=round(n / M.CYCLE, 2),
                   ground_speed_px_per_s=round(k * SCALE * math.sin(math.radians(VIEWS[view][0])), 1),
                   ground_speed_body_heights_per_s=round(k, 3), frames=frames), open(f"{OUT}/{name}.json", "w"), indent=1)


def label(c, x, y, t, size, bold=False, col=(.2, .2, .24)):
    c.select_font_face("DejaVu Sans", 0, 1 if bold else 0)
    c.set_font_size(size)
    c.set_source_rgb(*col)
    c.move_to(x - c.text_extents(t)[4] / 2, y)
    c.show_text(t)


def preview(name="run", names=NAMES):
    im = cairo.ImageSurface.create_from_png(f"{OUT}/{name}_side_8.png")
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, 2048, 1220)
    c = cairo.Context(s)
    c.set_source_rgb(1, 1, 1)
    c.paint()
    for r in (0, 1):
        g = 14 + r * 600 + GROUND
        c.set_source_rgb(.78, .80, .84)
        c.set_line_width(2)
        c.move_to(0, g)
        c.line_to(2048, g)
        c.stroke()
        c.save()
        c.rectangle(0, 14 + r * 600, 2048, CELL)
        c.clip()
        c.set_source_surface(im, 0, 14 + r * 600 - CELL * r)
        c.paint()
        c.restore()
        for i in range(4):
            label(c, 256 + 512 * i, g + 52, f"{i + 1 + 4 * r}. {names[i]}", 32, True)
    s.write_to_png(f"{IMG}/{name}_sheet_preview.png")


def animation(n=17, W=1200, H=790):
    """Both views over a floor that moves at the matching speed: a sliding foot would show at once."""
    out = []
    for i in range(n):
        q = i / n
        s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
        c = cairo.Context(s)
        c.set_source_rgb(.965, .97, .98)
        c.paint()
        for x, yaw, m in ((305, 74, False), (900, 45, True)):
            v = View(yaw, 9, 640, x, 700)
            c.save()
            c.rectangle(x - 290, 0, 580, H)
            c.clip()
            tile = R.STRIDE / 4                                      # a whole number of tiles per cycle, so the loop closes
            for k in range(-12, 13):
                z = (k - (q * 4) % 1) * tile
                for a, b, col in ((0, .5, (.90, .915, .935)), (.5, 1, (.935, .945, .96))):
                    P = v([V(-.20, 0, z + a * tile), V(.20, 0, z + a * tile), V(.20, 0, z + b * tile), V(-.20, 0, z + b * tile)])[0]
                    c.set_source_rgb(*col)
                    c.move_to(*P[0])
                    [c.line_to(*p) for p in P[1:]]
                    c.fill()
            up = (R.height(q) - .466) / .028                         # contact shadow, softer in flight
            sh = v([V(.16 * math.cos(t) * (1 - .15 * up), 0, .02 + .27 * math.sin(t) * (1 - .15 * up)) for t in np.linspace(0, 6.283, 60)])[0]
            c.set_source_rgba(.25, .29, .38, .20 - .07 * up)
            c.move_to(*sh[0])
            [c.line_to(*p) for p in sh[1:]]
            c.fill()
            figure(c, q, yaw, 9, 640, x, 700, m, 1.25)
            c.restore()
        s.write_to_png("/tmp/_f.png")
        out.append(Image.open("/tmp/_f.png").convert("RGB"))
    pal = Image.new("RGB", (W, H * 3))
    [pal.paste(out[k], (0, H * j)) for j, k in enumerate((0, 6, 12))]
    pal = pal.quantize(200, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    g = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in out]
    g[0].save(f"{IMG}/run_animation.gif", save_all=True, append_images=g[1:], duration=40, loop=0, optimize=False, disposal=1)
    return out


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    sheet("run_side_8", "side", 8, 4)
    sheet("run_side_16", "side", 16, 4)
    sheet("run_side_8_muscles", "side", 8, 4, True)
    sheet("run_threequarter_8", "threequarter", 8, 4)
    sheet("run_threequarter_16", "threequarter", 16, 4)
    preview()
    f = animation()
    a = Image.new("RGB", (2400, 2370))
    [a.paste(f[k], (1200 * (j % 2), 790 * (j // 2))) for j, k in enumerate((0, 3, 6, 8, 11, 14))]
    a.save("/tmp/anim_check.png")
