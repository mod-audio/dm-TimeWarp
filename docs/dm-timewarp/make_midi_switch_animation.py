"""Animation for the dm-TimeWarp manual: turning the MIDI switch on.

Drawn on the plugin's own panel (the clean panel rebuilt from Dave's annotated pictures). The "on" look is the plugin's
own stylesheet (lv2/dm-TimeWarp.lv2/modgui/stylesheet-dm-timewarp.css, .mod-switch-image.on: background #0CC0C0, the
knob moves to the right). The finger is the semi-transparent circle of Paulo's animations.
usage: uv run --with pillow python make_midi_switch_animation.py source/panel-clean.png images/dm-timewarp-midi-switch
"""
import math
import sys

from PIL import Image, ImageDraw, ImageFont

FPS = 20
SCALE = 2.5
CROP = (952, 34, 1039, 100)          # the MIDI switch and its label, in panel pixels
SW = (966, 60, 1025, 91)            # the MIDI switch outline, in panel pixels
KNOB_R = 10
KNOB_OFF, KNOB_ON = 982, 1009
PANEL_FILL = (34, 31, 37, 235)
TEAL = (12, 192, 192, 255)
GREY = (120, 120, 120, 255)   # the knob as the panel picture shows it
FONT = "/System/Library/Fonts/Avenir Next.ttc"
T_TOTAL = 6.0


def ease(x):
    x = min(max(x, 0.), 1.)
    return x * x * (3 - 2 * x)


def base_image(path):
    im = Image.open(path).convert("RGBA")
    d = ImageDraw.Draw(im)
    d.rectangle((1044, 30, 1076, 236), fill=PANEL_FILL)   # hide the mix side
    return im


def draw_switch(im, k):
    """k: 0 = off, 1 = on."""
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = SW
    d.rounded_rectangle((x0 + 3, y0 + 3, x1 - 3, y1 - 3), 13, fill=PANEL_FILL)
    if k > 0:
        a = int(255 * k)
        d.rounded_rectangle((x0 + 3, y0 + 3, x1 - 3, y1 - 3), 13, fill=TEAL[:3] + (a,))
    cx = KNOB_OFF + (KNOB_ON - KNOB_OFF) * k
    cy = (y0 + y1) / 2
    d.ellipse((cx - KNOB_R, cy - KNOB_R, cx + KNOB_R, cy + KNOB_R), fill=GREY)


def frame(base, t):
    im = base.copy()
    # timeline: idle off, finger comes in, tap at 1.6 s, switch slides, hold, finger leaves
    k = ease((t - 1.7) / 0.25)
    if k > 0:
        draw_switch(im, k)
    im = im.crop(CROP)
    im = im.resize((int(im.width * SCALE), int(im.height * SCALE)), Image.LANCZOS)
    ow = max(im.width, 280)
    ox = (ow - im.width) // 2
    out = Image.new("RGBA", (ow, im.height + 36), (20, 24, 41, 255))
    out.alpha_composite(im, (ox, 0))
    # finger
    tx = ((SW[0] + SW[2]) / 2 - CROP[0]) * SCALE + ox
    ty = ((SW[1] + SW[3]) / 2 - CROP[1]) * SCALE
    sx, sy = ox + im.width - 10, im.height - 6
    if t < 0.6:
        f = None
    elif t < 1.5:
        p = ease((t - 0.6) / 0.9)
        f = (sx + (tx - sx) * p, sy + (ty - sy) * p, 11 * SCALE)
    elif t < 1.9:
        press = math.sin((t - 1.5) / 0.4 * math.pi)
        f = (tx, ty, (11 - 2.5 * press) * SCALE)
    elif t < 2.1:
        f = (tx, ty, 11 * SCALE)
    elif t < 2.9:
        p = ease((t - 2.1) / 0.8)
        f = (tx + (sx - tx) * p, ty + (sy - ty) * p, 11 * SCALE)
    else:
        f = None
    if f:
        ov = Image.new("RGBA", out.size, (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        x, y, r = f
        od.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 110), outline=(255, 255, 255, 200), width=2)
        out.alpha_composite(ov)
    d = ImageDraw.Draw(out)
    fnt = ImageFont.truetype(FONT, 15, index=2)
    label = "Tap MIDI to turn it on" if k < 1 else "MIDI on: notes trigger the voices"
    d.text((out.width / 2, im.height + 18), label, font=fnt, fill=(230, 233, 247), anchor="mm")
    return out.convert("RGB")


def main():
    base = base_image(sys.argv[1])
    out = sys.argv[2]
    frames = [frame(base, i / FPS) for i in range(int(T_TOTAL * FPS))]
    ms = int(1000 / FPS)
    frames[0].save(out + ".webp", save_all=True, append_images=frames[1:], duration=ms, loop=0, quality=75, method=6)
    if len(sys.argv) > 3:
        for s in (0.2, 1.2, 2.5):
            frame(base, s).save(f"{sys.argv[3]}-{s}.png")


if __name__ == "__main__":
    main()
