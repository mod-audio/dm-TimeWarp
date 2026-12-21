"""Animation for the dm-TimeWarp manual: what MIDI notes do when MIDI is on.

Drawn, not recorded. What it shows follows Dave's code (mod-audio/dm-TimeWarp main, dfcae68):
- each note plays the buffer at its own pitch, middle C (note 60) at the original pitch (notes/note.rs);
- velocity sets the volume (notes/note.rs: gain = sqrt(velocity));
- each voice follows Attack, Decay, Sustain, Release (voices/adsr.rs);
- up to Voices notes sound at once (notes.rs).
usage: uv run --with pillow python make_midi_animation.py images/dm-timewarp-midi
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
DIM = (78, 84, 110)
VOICE_COLORS = [(63, 217, 223), (155, 93, 229), (255, 185, 56)]
FONT = "/System/Library/Fonts/Avenir Next.ttc"


def font(size, bold=False):
    return ImageFont.truetype(FONT, size, index=2 if bold else 0)


F_TITLE, F_SUB, F_LABEL, F_VAL, F_SMALL = font(30, True), font(22), font(17, True), font(18), font(15)

# envelope, in seconds (slowed down so it can be seen)
A, D, S, R = 0.35, 0.7, 0.6, 1.0
T_TOTAL = 11.0
NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]

# (note, velocity 0..1, on time, off time)
EVENTS = [
    (60, 0.55, 0.6, 7.2),   # middle C: original pitch
    (67, 0.55, 2.2, 7.6),   # G: 7 semitones up
    (72, 1.00, 3.8, 8.0),   # C an octave up, played hard: louder
]


def name(n):
    return f"{NAMES[n % 12]}{n // 12 - 1}"


def env(t, on, off):
    """(level 0..1, stage) of a voice at time t, as voices/adsr.rs shapes it (decay and release with a cubic curve)."""
    if t < on:
        return 0., ""
    def held(x):
        if x < A:
            return x / A, "Attack"
        if x < A + D:
            k = 1 - (x - A) / D
            return k ** 3 * (1 - S) + S, "Decay"
        return S, "Sustain"
    if t < off:
        return held(t - on)
    start, _ = held(off - on)
    x = (t - off) / R
    if x >= 1:
        return 0., ""
    return (1 - x) ** 3 * start, "Release"


def keyboard(d, x0, y0, pressed):
    lo, hi = 57, 76  # A3 .. E5
    white = [n for n in range(lo, hi + 1) if NAMES[n % 12].find("#") < 0]
    kw, kh = 40, 150
    pos = {}
    for i, n in enumerate(white):
        x = x0 + i * kw
        col = pressed.get(n)
        fill = col if col else (226, 229, 240)
        d.rectangle((x, y0, x + kw - 2, y0 + kh), fill=fill)
        pos[n] = x + kw / 2
        if n == 60:
            d.text((x + kw / 2, y0 + kh - 14), "C4", font=F_SMALL, fill=(40, 44, 60), anchor="mm")
    for n in range(lo, hi + 1):
        if "#" in NAMES[n % 12]:
            x = pos[n - 1] + kw / 2 - 12
            col = pressed.get(n)
            d.rectangle((x, y0, x + 24, y0 + kh * 0.6), fill=col if col else (30, 32, 42))
    return pos


def frame(t):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.text((40, 38), "MIDI on, Voices 3", font=F_TITLE, fill=TEXT, anchor="lm")
    d.text((40, 82), "Each note plays the buffer at its own pitch. Middle C (C4) is the original pitch.",
           font=F_SUB, fill=MUTED, anchor="lm")

    pressed = {}
    for i, (n, vel, on, off) in enumerate(EVENTS):
        if on <= t < off:
            pressed[n] = VOICE_COLORS[i]
    keyboard(d, 40, 150, pressed)

    # velocity of the notes being played
    d.text((40, 330), "VELOCITY", font=F_LABEL, fill=MUTED, anchor="lm")
    for i, (n, vel, on, off) in enumerate(EVENTS):
        y = 362 + i * 34
        d.text((40, y), name(n), font=F_VAL, fill=TEXT if on <= t < off else DIM, anchor="lm")
        d.rounded_rectangle((95, y - 9, 95 + 380, y + 9), 6, fill=PANEL)
        if on <= t < off:
            d.rounded_rectangle((95, y - 9, 95 + int(380 * vel), y + 9), 6, fill=VOICE_COLORS[i])
        label = "hard" if vel > 0.8 else "medium"
        d.text((490, y), label if on <= t < off else "", font=F_SMALL, fill=MUTED, anchor="lm")

    # voices
    vx0, vx1 = 640, 1160
    d.text((vx0, 135), "VOICES PLAYING", font=F_LABEL, fill=MUTED, anchor="lm")
    for i, (n, vel, on, off) in enumerate(EVENTS):
        y0 = 155 + i * 105
        d.rounded_rectangle((vx0, y0, vx1, y0 + 92), 10, fill=PANEL)
        lvl, stage = env(t, on, off)
        col = VOICE_COLORS[i]
        semis = n - 60
        if stage:
            pitch = "original pitch" if semis == 0 else f"{semis:+d} semitones"
            d.text((vx0 + 16, y0 + 24), f"Voice {i + 1}: {name(n)}", font=F_LABEL, fill=TEXT, anchor="lm")
            d.text((vx0 + 16, y0 + 50), pitch, font=F_VAL, fill=col, anchor="lm")
            d.text((vx0 + 16, y0 + 74), stage, font=F_SMALL, fill=MUTED, anchor="lm")
        else:
            d.text((vx0 + 16, y0 + 46), f"Voice {i + 1}: free", font=F_LABEL, fill=DIM, anchor="lm")
        # level trace over the last 3 s
        gx0, gx1, gy0, gy1 = vx0 + 210, vx1 - 16, y0 + 12, y0 + 80
        span = 3.0
        prev = None
        for px in range(gx0, gx1):
            tt = t - span + (px - gx0) / (gx1 - gx0) * span
            l2, _ = env(tt, on, off)
            l2 *= math.sqrt(vel)
            yy = gy1 - l2 * (gy1 - gy0)
            if l2 > 0:
                d.line((px, yy, px, gy1), fill=tuple(int(c * 0.35 + p * 0.65) for c, p in zip(col, PANEL)))
            if prev is not None and (l2 > 0 or prev[1] < gy1):
                d.line((px - 1, prev[1], px, yy), fill=col, width=2)
            prev = (px, yy)

    d.text((W - 20, H - 14), "illustration", font=font(14), fill=(96, 104, 138), anchor="rm")
    return im


def main():
    base = sys.argv[1]
    frames = [frame(i / FPS).resize((960, 400), Image.LANCZOS) for i in range(int(T_TOTAL * FPS))]
    ms = int(1000 / FPS)
    frames[0].save(base + ".webp", save_all=True, append_images=frames[1:], duration=ms, loop=0, quality=72, method=6)
    pal = [f.resize((720, 300), Image.LANCZOS).convert("P", palette=Image.ADAPTIVE, colors=48) for f in frames[::2]]
    pal[0].save(base + ".gif", save_all=True, append_images=pal[1:], duration=ms * 2, loop=0, optimize=True)
    if len(sys.argv) > 2:
        for s in (1.0, 4.5, 7.8):
            frame(s).save(f"{sys.argv[2]}-{s}.png")


if __name__ == "__main__":
    main()
