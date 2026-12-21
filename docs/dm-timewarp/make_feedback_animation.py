"""Animation for the dm-TimeWarp manual: the feedback path (Recycle, Feedback, the two filters) and Record / Dub.

Drawn, not recorded. What it shows follows Dave's code (mod-audio/dm-TimeWarp main, dfcae68, time_warp/src/lib.rs):
- write_to_delay: while recording, the buffer is written with input + feedback; while not, with its own output (mix.rs);
- get_feedback: feedback = (buffer output blended with the grains' output by Recycle) * Feedback, then the filters.
usage: uv run --with pillow python make_feedback_animation.py images/dm-timewarp-feedback
"""
import math
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 500
FPS = 20
BG = (20, 24, 41)
PANEL = (12, 15, 28)
TEXT = (230, 233, 247)
MUTED = (154, 163, 199)
DIM = (62, 68, 94)
C_IN = (226, 229, 240)
C_BUF = (63, 217, 223)
C_GRAIN = (155, 93, 229)
C_FB = (255, 185, 56)
FONT = "/System/Library/Fonts/Avenir Next.ttc"


def font(size, bold=False):
    return ImageFont.truetype(FONT, size, index=2 if bold else 0)


F_TITLE, F_SUB, F_BOX, F_SMALL = font(30, True), font(21), font(18, True), font(15)

T_ON, T_SWITCH, T_OFF = 7.0, 1.0, 5.5
T_TOTAL = T_ON + T_SWITCH + T_OFF

# boxes: name -> (x0, y0, x1, y1)
B = {
    "in": (40, 160, 150, 210),
    "sum": (205, 165, 245, 205),
    "rec": (300, 160, 420, 210),
    "buffer": (480, 150, 660, 220),
    "grains": (760, 150, 940, 220),
    "out": (1040, 160, 1160, 210),
    "recycle": (700, 330, 860, 380),
    "feedback": (500, 330, 640, 380),
    "filters": (240, 330, 440, 380),
}


def mid(b, side):
    x0, y0, x1, y1 = B[b]
    return {"l": (x0, (y0 + y1) / 2), "r": (x1, (y0 + y1) / 2), "t": ((x0 + x1) / 2, y0), "b": ((x0 + x1) / 2, y1),
            "c": ((x0 + x1) / 2, (y0 + y1) / 2)}[side]


def path_len(pts):
    return sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))


def point_on(pts, f):
    L = path_len(pts) * f
    for i in range(len(pts) - 1):
        seg = math.dist(pts[i], pts[i + 1])
        if L <= seg or i == len(pts) - 2:
            k = 0 if seg == 0 else min(L / seg, 1)
            return (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * k, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * k)
        L -= seg
    return pts[-1]


buf_x = mid("buffer", "b")[0] - 40
grain_x = mid("grains", "b")[0]
PATHS = {
    "input": [mid("in", "r"), mid("sum", "l")],
    "sum_rec": [mid("sum", "r"), mid("rec", "l")],
    "rec_buf": [mid("rec", "r"), mid("buffer", "l")],
    "buf_grains": [mid("buffer", "r"), mid("grains", "l")],
    "grains_out": [mid("grains", "r"), mid("out", "l")],
    "buf_tap": [(buf_x + 80, B["buffer"][3]), (buf_x + 80, 300), (740, 300), (740, B["recycle"][1])],
    "grain_tap": [(grain_x, B["grains"][3]), (grain_x, 355), (B["recycle"][2], 355)],
    "recycle_fb": [mid("recycle", "l"), mid("feedback", "r")],
    "fb_filters": [mid("feedback", "l"), mid("filters", "r")],
    "filters_sum": [mid("filters", "l"), (225, 355), mid("sum", "b")],
    "self": [(B["buffer"][0] + 30, B["buffer"][1]), (B["buffer"][0] + 30, 110), (B["buffer"][2] - 30, 110),
             (B["buffer"][2] - 30, B["buffer"][1])],
}


def arrow(d, pts, col, width=3):
    d.line(pts, fill=col, width=width, joint="curve")
    (x0, y0), (x1, y1) = pts[-2], pts[-1]
    a = math.atan2(y1 - y0, x1 - x0)
    s = 11
    d.polygon([(x1, y1), (x1 - s * math.cos(a - 0.45), y1 - s * math.sin(a - 0.45)),
               (x1 - s * math.cos(a + 0.45), y1 - s * math.sin(a + 0.45))], fill=col)


def dots(d, pts, t, col, amount=1.0, speed=90.):
    if amount <= 0.02:
        return
    L = path_len(pts)
    gap = 34
    off = (t * speed) % gap
    r = 3 + 3 * amount
    n = int(L / gap) + 1
    for k in range(n):
        f = (off + k * gap) / L
        if f <= 1:
            x, y = point_on(pts, f)
            d.ellipse((x - r, y - r, x + r, y + r), fill=col)


def box(d, b, label, col_text, col_edge, sub=None):
    x0, y0, x1, y1 = B[b]
    d.rounded_rectangle((x0, y0, x1, y1), 10, fill=PANEL, outline=col_edge, width=2)
    cy = (y0 + y1) / 2 - (8 if sub else 0)
    d.text(((x0 + x1) / 2, cy), label, font=F_BOX, fill=col_text, anchor="mm")
    if sub:
        d.text(((x0 + x1) / 2, cy + 20), sub, font=F_SMALL, fill=MUTED, anchor="mm")


def recycle_at(t):
    if t < 1.5:
        return 0.
    if t < 4.0:
        return (t - 1.5) / 2.5
    if t < 5.5:
        return 1.
    return 1 - 0.5 * min((t - 5.5) / 1.0, 1.)


def mixc(c, k, base=DIM):
    return tuple(int(base[i] + (c[i] - base[i]) * k) for i in range(3))


def frame(t):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    if t < T_ON:
        rec = 1.
    elif t < T_ON + T_SWITCH:
        rec = 1 - (t - T_ON) / T_SWITCH
    else:
        rec = 0.
    rc = recycle_at(min(t, T_ON))
    on = rec > 0.5

    if on:
        title = "Record / Dub on"
        sub = "The buffer takes your playing plus the feedback path, which runs through the two filters."
    else:
        title = "Record / Dub off"
        sub = "The buffer keeps what it holds. The feedback path, and its filters, do nothing."
    d.text((40, 38), title, font=F_TITLE, fill=TEXT, anchor="lm")
    d.text((40, 80), sub, font=F_SUB, fill=MUTED, anchor="lm")

    a_fb = rec
    col_in = mixc(C_IN, rec)
    col_fb = mixc(C_FB, a_fb)
    # main line
    arrow(d, PATHS["input"], col_in)
    arrow(d, PATHS["sum_rec"], col_in)
    arrow(d, PATHS["rec_buf"], mixc(C_BUF, rec))
    arrow(d, PATHS["buf_grains"], C_BUF)
    arrow(d, PATHS["grains_out"], C_GRAIN)
    # feedback path
    arrow(d, PATHS["buf_tap"], mixc(C_BUF, a_fb * (1 - rc) * 0.8 + 0.2 * a_fb))
    arrow(d, PATHS["grain_tap"], mixc(C_GRAIN, a_fb * rc * 0.8 + 0.2 * a_fb))
    arrow(d, PATHS["recycle_fb"], col_fb)
    arrow(d, PATHS["fb_filters"], col_fb)
    arrow(d, PATHS["filters_sum"], col_fb)
    # buffer keeping its content
    arrow(d, PATHS["self"], mixc(C_BUF, 1 - rec))

    dots(d, PATHS["input"], t, C_IN, rec)
    dots(d, PATHS["sum_rec"], t, C_IN, rec)
    dots(d, PATHS["rec_buf"], t, C_BUF, rec)
    dots(d, PATHS["buf_grains"], t, C_BUF, 1.)
    dots(d, PATHS["grains_out"], t, C_GRAIN, 1.)
    dots(d, PATHS["buf_tap"], t, C_BUF, rec * (1 - rc))
    dots(d, PATHS["grain_tap"], t, C_GRAIN, rec * rc)
    for p in ("recycle_fb", "fb_filters", "filters_sum"):
        dots(d, PATHS[p], t, C_FB, rec * 0.8)
    dots(d, PATHS["self"], t, C_BUF, 1 - rec)

    box(d, "in", "INPUT", TEXT, MUTED)
    x0, y0, x1, y1 = B["sum"]
    d.ellipse((x0, y0, x1, y1), fill=PANEL, outline=mixc(C_FB, rec, MUTED), width=2)
    d.text(((x0 + x1) / 2, (y0 + y1) / 2 - 2), "+", font=F_BOX, fill=TEXT, anchor="mm")
    box(d, "rec", "REC / DUB", TEXT if on else MUTED, (255, 102, 103) if on else DIM, "on" if on else "off")
    box(d, "buffer", "BUFFER", TEXT, C_BUF)
    box(d, "grains", "GRAINS", TEXT, C_GRAIN)
    box(d, "out", "WET OUT", TEXT, MUTED)
    box(d, "recycle", "RECYCLE", TEXT if on else MUTED, col_fb, f"{rc:.2f}")
    box(d, "feedback", "FEEDBACK", TEXT if on else MUTED, col_fb, "× amount")
    box(d, "filters", "HIGHPASS · LOWPASS", TEXT if on else MUTED, col_fb)

    d.text((622, 286), f"buffer's own sound  {1 - rc:.0%}", font=F_SMALL, fill=mixc(C_BUF, rec, DIM), anchor="lm")
    d.text((grain_x + 10, 290), f"processed (grains)  {rc:.0%}", font=F_SMALL, fill=mixc(C_GRAIN, rec, DIM), anchor="lm")
    if not on:
        d.text((B["buffer"][2] - 14, 118), "keeps what it holds", font=F_SMALL, fill=C_BUF, anchor="lm")
    d.text((40, 440), "Recycle 0: only the buffer's own sound is fed back.  Recycle 1: only the processed sound.",
           font=F_SMALL, fill=MUTED, anchor="lm")
    d.text((W - 20, H - 14), "illustration", font=font(14), fill=(96, 104, 138), anchor="rm")
    return im


def main():
    base = sys.argv[1]
    frames = [frame(i / FPS).resize((960, 400), Image.LANCZOS) for i in range(int(T_TOTAL * FPS))]
    ms = int(1000 / FPS)
    frames[0].save(base + ".webp", save_all=True, append_images=frames[1:], duration=ms, loop=0, quality=60, method=6)
    pal = [f.resize((720, 300), Image.LANCZOS).convert("P", palette=Image.ADAPTIVE, colors=48) for f in frames[::2]]
    pal[0].save(base + ".gif", save_all=True, append_images=pal[1:], duration=ms * 2, loop=0, optimize=True)
    if len(sys.argv) > 2:
        for s in (0.5, 4.5, 11.0):
            frame(s).save(f"{sys.argv[2]}-{s}.png")


if __name__ == "__main__":
    main()
