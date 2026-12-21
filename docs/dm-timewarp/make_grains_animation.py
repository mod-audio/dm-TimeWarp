"""Animation for the dm-TimeWarp manual: straight playback (Density min, Size max) vs granular (Density up, Size down).

Drawn, not recorded. What it shows follows Dave's code (mod-audio/dm-TimeWarp main, dfcae68):
- straight when Density is 1 and Size is at its maximum (voices.rs: is_in_granular_mode = size < 1 || density > 1);
- a new grain starts every grain_duration / density (grain_trigger.rs), so Density grains overlap;
- each grain fades in and out (grain.rs get_grain_fade); at Density 1 the fades are short.
usage: uv run --with pillow python make_grains_animation.py images/dm-timewarp-straight-vs-grains   (writes OUT_BASENAME.webp and OUT_BASENAME.gif)
"""
import math
import random
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 500
FPS = 20
BG = (20, 24, 41)          # manual dark sheet
PANEL = (12, 15, 28)
TEXT = (230, 233, 247)
MUTED = (154, 163, 199)
ACCENT = (63, 217, 223)    # manual accentDark
LANE_COLORS = [(63, 217, 223), (155, 93, 229), (255, 185, 56), (255, 102, 103)]
FONT = "/System/Library/Fonts/Avenir Next.ttc"


def font(size, bold=False):
    return ImageFont.truetype(FONT, size, index=2 if bold else 0)


F_TITLE, F_SUB, F_LABEL, F_VAL = font(30, True), font(22), font(17, True), font(18)

# layout
BX0, BX1 = 300, 1160        # buffer strip x range
BY0, BY1 = 150, 220         # buffer strip y range
LANES_Y0, LANE_H, LANE_GAP = 250, 44, 10

random.seed(7)
N = BX1 - BX0
env = [0.35 + 0.65 * abs(math.sin(i / N * math.pi * 5.3)) ** 1.5 for i in range(N)]
wave = [env[i] * (0.45 + 0.55 * random.random()) for i in range(N)]

# timeline (seconds)
T_STRAIGHT, T_TURN, T_GRAIN, T_BACK = 5.4, 1.6, 6.0, 1.2
T_TOTAL = T_STRAIGHT + T_TURN + T_GRAIN + T_BACK
GRAIN_LEN = 0.16            # grain length in granular part, as a fraction of the buffer
DENSITY_G = 4


def ease(x):
    x = min(max(x, 0.), 1.)
    return x * x * (3 - 2 * x)


def state(t):
    """mix: 0 = straight, 1 = granular."""
    if t < T_STRAIGHT:
        return 0.
    if t < T_STRAIGHT + T_TURN:
        return ease((t - T_STRAIGHT) / T_TURN)
    if t < T_STRAIGHT + T_TURN + T_GRAIN:
        return 1.
    return 1. - ease((t - T_STRAIGHT - T_TURN - T_GRAIN) / T_BACK)


def knob(d, cx, cy, value, label, shown):
    r = 46
    box = (cx - r, cy - r, cx + r, cy + r)
    d.arc(box, 135, 405, fill=(70, 76, 100), width=9)
    end = 135 + 270 * value
    if value > 0.005:
        d.arc(box, 135, end, fill=ACCENT, width=9)
    a = math.radians(end)
    d.line((cx + math.cos(a) * 14, cy + math.sin(a) * 14, cx + math.cos(a) * (r - 4), cy + math.sin(a) * (r - 4)),
           fill=TEXT, width=4)
    d.text((cx, cy - r - 22), label, font=F_LABEL, fill=TEXT, anchor="mm")
    d.text((cx, cy + r + 20), shown, font=F_VAL, fill=MUTED, anchor="mm")


def window(phase, fade):
    """Grain gain over its life (0..1): linear fades of `fade` of its length on each side, smoothed."""
    g = min(phase / fade, (1 - phase) / fade, 1.)
    g = max(g, 0.)
    return g * g * (3 - 2 * g)


def grains_at(t, m):
    """Active grains at time t: (lane, start fraction, length fraction, phase, fade).
    Stretch 1: the read position moves at the speed a grain reads, so each grain starts where the read position is."""
    if m <= 0.:
        t = t % T_STRAIGHT
        length, density, fade, p0, span, dur_scene = 1.0, 1, 0.04, 0.0, 1.0, T_STRAIGHT
    elif m >= 1. and t < T_STRAIGHT + T_TURN + T_GRAIN:
        t = t - T_STRAIGHT - T_TURN
        length, density, fade, p0, span, dur_scene = GRAIN_LEN, DENSITY_G, 0.35, 0.04, 0.92 - GRAIN_LEN, T_GRAIN
    else:
        return None
    speed = span / dur_scene               # buffer fractions per second
    dur = length / speed                   # seconds a grain lasts
    every = dur / density                  # a new grain starts this often
    out = []
    k_now = math.floor(t / every)
    for k in range(k_now - density - 1, k_now + 1):
        t0 = k * every
        phase = (t - t0) / dur
        if 0 <= phase < 1 and (m <= 0. or t0 >= -dur * 0.75):
            start = p0 + t0 * speed
            if m <= 0.:
                start = 0.
            out.append((k % density, start, length, phase, fade))
    return out


def blend(c, a, base=PANEL):
    return tuple(int(base[i] + (c[i] - base[i]) * a) for i in range(3))


def frame(t):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    m = state(t)

    # captions
    if m <= 0.:
        title = "Straight playback"
        sub = "One grain as long as the whole buffer: you hear the buffer straight."
    elif m >= 1. and t < T_STRAIGHT + T_TURN + T_GRAIN:
        title = "Granular territory"
        sub = f"Short grains start one after another, {DENSITY_G} at a time, each fading in and out."
    elif t < T_STRAIGHT + T_TURN:
        title = "Turn Density up and Size down…"
        sub = ""
    else:
        title = "…and back"
        sub = ""
    d.text((40, 38), title, font=F_TITLE, fill=TEXT, anchor="lm")
    if sub:
        d.text((40, 82), sub, font=F_SUB, fill=MUTED, anchor="lm")

    # knobs (Density 1 -> 4 of 16; Size max -> lower; Size shows no number: its scale is not linear)
    dens = 1 + (DENSITY_G - 1) * m
    knob(d, 105, 220, (dens - 1) / 15, "DENSITY", f"{round(dens)}")
    knob(d, 105, 390, 1 - 0.55 * m, "SIZE", "max" if m <= 0. else "")

    # buffer strip
    d.rounded_rectangle((BX0 - 8, BY0 - 30, BX1 + 8, BY1 + 8), 10, fill=PANEL)
    d.text((BX0, BY0 - 16), "BUFFER", font=F_LABEL, fill=MUTED, anchor="lm")
    gs = grains_at(t, m)
    lit = [0.] * N
    heads = []
    if gs:
        for lane, start, length, phase, fade in gs:
            g = window(phase, fade)
            for i in range(int(length * N)):
                x = int(start * N + i)
                if not 0 <= x < N: continue
                lit[x] = max(lit[x], g)
            heads.append((start + length * phase, lane, g))
    mid = (BY0 + BY1) // 2 + 4
    for i in range(N):
        h = wave[i] * (BY1 - BY0 - 14) / 2
        c = blend(TEXT, 0.25 + 0.75 * lit[i]) if lit[i] > 0 else (78, 84, 110)
        d.line((BX0 + i, mid - h, BX0 + i, mid + h), fill=c)

    # grain lanes
    lanes = DENSITY_G
    for ln in range(lanes):
        y0 = LANES_Y0 + ln * (LANE_H + LANE_GAP)
        d.rounded_rectangle((BX0 - 8, y0, BX1 + 8, y0 + LANE_H), 8, fill=PANEL)
    d.text((BX0, LANES_Y0 - 14), "GRAINS PLAYING", font=F_LABEL, fill=MUTED, anchor="lm")
    if gs:
        for lane, start, length, phase, fade in gs:
            y0 = LANES_Y0 + lane * (LANE_H + LANE_GAP)
            col = LANE_COLORS[lane % len(LANE_COLORS)]
            g = window(phase, fade)
            seg = int(length * N)
            pts_top = []
            for i in range(seg + 1):
                p = i / seg
                amp = window(p, fade)
                pts_top.append((p, amp))
            # draw the grain's window shape, wrapped around the buffer end
            for i in range(seg):
                p, amp = pts_top[i]
                x = int(start * N) + i
                if not 0 <= x < N: continue
                x += BX0
                played = p <= phase
                a = (0.95 if played else 0.35) * (0.4 + 0.6 * g)
                top = y0 + LANE_H - 6 - amp * (LANE_H - 12)
                d.line((x, top, x, y0 + LANE_H - 6), fill=blend(col, a))
            # its read head
            x = BX0 + int(min(max(start + length * phase, 0.), 0.999) * N)
            d.line((x, y0 + 3, x, y0 + LANE_H - 3), fill=TEXT, width=2)
    for pos, lane, g in heads:
        x = BX0 + int(min(max(pos, 0.), 0.999) * N)
        d.line((x, BY0 - 4, x, BY1 - 2), fill=blend(LANE_COLORS[lane % 4], 0.5 + 0.5 * g, BG), width=2)

    d.text((W - 20, H - 14), "illustration", font=font(14), fill=(96, 104, 138), anchor="rm")
    return im


def main():
    base = sys.argv[1]
    frames = [frame(i / FPS).resize((960, 400), Image.LANCZOS) for i in range(int(T_TOTAL * FPS))]
    ms = int(1000 / FPS)
    frames[0].save(base + ".webp", save_all=True, append_images=frames[1:], duration=ms, loop=0, quality=72, method=6)
    pal = [f.resize((720, 300), Image.LANCZOS).convert("P", palette=Image.ADAPTIVE, colors=48) for f in frames[::2]]
    pal[0].save(base + ".gif", save_all=True, append_images=pal[1:], duration=ms * 2, loop=0, optimize=True)
    frame(2.0).save(base + "-still-straight.png")
    frame(T_STRAIGHT + T_TURN + 3.0).save(base + "-still-grains.png")


if __name__ == "__main__":
    main()
