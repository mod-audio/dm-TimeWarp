"""Animation for the dm-TimeWarp manual: turning the MIDI switch on.

The switch is drawn from the plugin's own stylesheet (lv2/dm-TimeWarp.lv2/modgui/stylesheet-dm-timewarp.css):
.mod-switch-image 60 x 30 px, 2.5 px border #797979, 4 px padding, round; .circle 20 px #797979; .on: background
#0CC0C0, circle at the right. .mod-param-title: #ECECEC, 11.5 px, weight 600, 4 px below. Panel #211F24 (.midi-controls).
The finger is the semi-transparent circle of Paulo's animations.
usage: uv run --with pillow python make_midi_switch_animation.py images/dm-timewarp-midi-switch
"""
import math
import sys

from PIL import Image, ImageDraw, ImageFont

FPS = 20
S = 2            # output pixels per CSS pixel
SS = 4           # supersampling, for smooth edges
LW, LH = 140, 64  # canvas in CSS pixels (panel part)
CAP = 20          # caption strip, CSS pixels
PANEL = (33, 31, 36)
BORDER = (121, 121, 121)
TEAL = (12, 192, 192)
TITLE = (236, 236, 236)
PAGE = (20, 24, 41)
FONT = "/System/Library/Fonts/Avenir Next Condensed.ttc"
FONT_CAP = "/System/Library/Fonts/Avenir Next.ttc"
T_TOTAL = 5.0
SW_X, SW_Y = (LW - 60) / 2, 26   # switch top-left, CSS pixels


def ease(x):
    x = min(max(x, 0.), 1.)
    return x * x * (3 - 2 * x)


def frame(t):
    k = ease((t - 1.7) / 0.2)
    u = S * SS
    im = Image.new("RGB", (LW * u, (LH + CAP) * u), PAGE)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, LW * u, LH * u), fill=PANEL)
    d.text((LW / 2 * u, (SW_Y - 4 - 6.5) * u), "MIDI", font=ImageFont.truetype(FONT, int(11.5 * u), index=2),
           fill=TITLE, anchor="mm")
    x0, y0, x1, y1 = SW_X, SW_Y, SW_X + 60, SW_Y + 30
    if k > 0:
        fill = tuple(int(PANEL[i] + (TEAL[i] - PANEL[i]) * k) for i in range(3))
    else:
        fill = PANEL
    d.rounded_rectangle((x0 * u, y0 * u, x1 * u, y1 * u), 15 * u, fill=fill, outline=BORDER, width=int(2.5 * u))
    cx_off, cx_on = x0 + 2.5 + 4 + 10, x1 - 2.5 - 4 - 10
    cx, cy = cx_off + (cx_on - cx_off) * k, (y0 + y1) / 2
    d.ellipse(((cx - 10) * u, (cy - 10) * u, (cx + 10) * u, (cy + 10) * u), fill=BORDER)

    # finger: comes in, taps, leaves
    tx, ty = (x0 + x1) / 2, cy
    sx, sy = LW - 8, LH + 4
    f = None
    if 0.6 <= t < 1.5:
        p = ease((t - 0.6) / 0.9)
        f = (sx + (tx - sx) * p, sy + (ty - sy) * p, 11)
    elif 1.5 <= t < 1.9:
        f = (tx, ty, 11 - 2.5 * math.sin((t - 1.5) / 0.4 * math.pi))
    elif 1.9 <= t < 2.1:
        f = (tx, ty, 11)
    elif 2.1 <= t < 2.9:
        p = ease((t - 2.1) / 0.8)
        f = (tx + (sx - tx) * p, ty + (sy - ty) * p, 11)
    if f:
        ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        x, y, r = f
        od.ellipse(((x - r) * u, (y - r) * u, (x + r) * u, (y + r) * u), fill=(255, 255, 255, 110),
                   outline=(255, 255, 255, 200), width=int(1 * u))
        im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
        d = ImageDraw.Draw(im)

    label = "Tap MIDI to turn it on" if k < 1 else "MIDI on: notes trigger the voices"
    d.text((LW / 2 * u, (LH + CAP / 2) * u), label, font=ImageFont.truetype(FONT_CAP, int(7 * u), index=5),
           fill=(230, 233, 247), anchor="mm")
    return im.resize((LW * S, (LH + CAP) * S), Image.LANCZOS)


def main():
    out = sys.argv[1]
    frames = [frame(i / FPS) for i in range(int(T_TOTAL * FPS))]
    frames[0].save(out + ".webp", save_all=True, append_images=frames[1:], duration=int(1000 / FPS), loop=0,
                   quality=85, method=6)
    if len(sys.argv) > 2:
        for s in (0.2, 1.2, 2.5):
            frame(s).save(f"{sys.argv[2]}-{s}.png")


if __name__ == "__main__":
    main()
