"""Draw the Night Shift Operator mission patch (build-time only, uses Pillow).

Concept: a stitched circular sleeve patch on warm cream card. Inside an
ink-navy disc, a mustard crescent cradles a cream robot operator head with
a dark visor, orange ear-dials and antenna beacon; a burnt-orange orbit
swoosh cuts diagonally across. Flat mid-century screen-print colours,
bold silhouettes, arc lettering that stays readable at sleeve size.
"""
import math
from PIL import Image, ImageDraw, ImageFont

S = 2048
INK = (11, 29, 51)
CREAM = (242, 230, 201)
PAPER = (239, 227, 194)
ORANGE = (232, 93, 38)
MUSTARD = (242, 183, 5)
TEAL = (23, 107, 110)
RED = (190, 52, 38)

BLACK = "/usr/share/fonts/truetype/noto/NotoSansDisplay-Black.ttf"
COND = "/usr/share/fonts/truetype/noto/NotoSans-ExtraCondensedBold.ttf"
MONO = "/usr/share/fonts/truetype/noto/NotoSansMono-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def arc_text(base, text, cx, cy, radius, center_deg, span_deg, fnt, fill, flip=False):
    """Place letters along an arc; flip=True for bottom arc (letters upright)."""
    n = len(text)
    for i, ch in enumerate(text):
        t = 0 if n == 1 else i / (n - 1)
        if flip:
            ang = center_deg + span_deg / 2 - span_deg * t
        else:
            ang = center_deg - span_deg / 2 + span_deg * t
        a = math.radians(ang)
        x, y = cx + radius * math.cos(a), cy + radius * math.sin(a)
        # render char on its own tile, rotate tangent to the circle
        tile = Image.new("RGBA", (420, 420), (0, 0, 0, 0))
        td = ImageDraw.Draw(tile)
        td.text((210, 210), ch, font=fnt, fill=fill, anchor="mm")
        rot = -(ang + 90) if not flip else -(ang - 90)
        tile = tile.rotate(rot, resample=Image.BICUBIC, center=(210, 210))
        base.alpha_composite(tile, (int(x - 210), int(y - 210)))


def star(d, cx, cy, r, fill):
    pts = []
    for i in range(8):
        ang = math.pi / 2 + i * math.pi / 4
        rr = r if i % 2 == 0 else r * 0.32
        pts.append((cx + rr * math.cos(ang), cy - rr * math.sin(ang)))
    d.polygon(pts, fill=fill)


def main():
    img = Image.new("RGBA", (S, S), PAPER + (255,))
    d = ImageDraw.Draw(img)
    cx = cy = S // 2

    # faint halftone dots in card corners (screen-print feel, kept subtle)
    for gx in range(90, S, 92):
        for gy in range(90, S, 92):
            if math.hypot(gx - cx, gy - cy) > 960:
                d.ellipse([gx - 7, gy - 7, gx + 7, gy + 7], fill=(216, 199, 158, 255))

    # --- patch disc -------------------------------------------------
    R = 905
    d.ellipse([cx - R - 26, cy - R - 26, cx + R + 26, cy + R + 26], fill=ORANGE)
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=INK)
    # stitched ring
    for i in range(72):
        a0 = i * 5
        d.arc([cx - 845, cy - 845, cx + 845, cy + 845], a0, a0 + 2.6,
              fill=CREAM, width=13)
    d.ellipse([cx - 792, cy - 792, cx + 792, cy + 792], outline=(58, 92, 128), width=6)

    # stars kept well inside the lettering ring so nothing touches the type
    for (sx, sy, sr) in [(1500, 760, 40), (1420, 1080, 30), (560, 1240, 30)]:
        star(d, sx, sy, sr, CREAM)
    for (sx, sy) in [(480, 900), (1580, 980)]:
        d.ellipse([sx - 13, sy - 13, sx + 13, sy + 13], fill=MUSTARD)

    # --- crescent moon cradling the operator ------------------------
    moon = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    md = ImageDraw.Draw(moon)
    md.ellipse([cx - 560, cy - 470, cx + 380, cy + 470], fill=MUSTARD + (255,))
    md.ellipse([cx - 330, cy - 520, cx + 610, cy + 420], fill=(0, 0, 0, 0))
    # punch the bite with destination-out via mask trick
    bite = Image.new("L", (S, S), 0)
    bd = ImageDraw.Draw(bite)
    bd.ellipse([cx - 330, cy - 520, cx + 610, cy + 420], fill=255)
    alpha = moon.split()[3]
    from PIL import ImageChops
    moon.putalpha(ImageChops.subtract(alpha, bite))
    img.alpha_composite(moon)
    d = ImageDraw.Draw(img)

    # --- robot operator head ----------------------------------------
    hx, hy = cx + 120, cy - 40          # head centre
    hw, hh = 560, 520                    # head size
    # antenna + beacon
    d.line([hx, hy - hh // 2, hx, hy - hh // 2 - 150], fill=CREAM, width=34)
    d.ellipse([hx - 58, hy - hh // 2 - 262, hx + 58, hy - hh // 2 - 146], fill=ORANGE)
    d.ellipse([hx - 58, hy - hh // 2 - 262, hx + 58, hy - hh // 2 - 146],
              outline=INK, width=14)
    # ear dials
    for ex in (hx - hw // 2 - 62, hx + hw // 2 + 62):
        d.ellipse([ex - 78, hy - 78, ex + 78, hy + 78], fill=ORANGE, outline=INK, width=14)
        d.ellipse([ex - 30, hy - 30, ex + 30, hy + 30], fill=INK)
    # head shell
    d.rounded_rectangle([hx - hw // 2, hy - hh // 2, hx + hw // 2, hy + hh // 2],
                        radius=150, fill=CREAM, outline=INK, width=22)
    # brow band (teal cap stripe)
    d.rounded_rectangle([hx - hw // 2 + 8, hy - hh // 2 + 8, hx + hw // 2 - 8, hy - 118],
                        radius=140, fill=TEAL)
    d.rectangle([hx - hw // 2 + 8, hy - 190, hx + hw // 2 - 8, hy - 118], fill=TEAL)
    star(d, hx, hy - 185, 52, MUSTARD)
    # visor
    d.rounded_rectangle([hx - 205, hy - 78, hx + 205, hy + 92], radius=85, fill=INK)
    for ex in (hx - 102, hx + 102):     # eyes: two mustard lamps
        d.ellipse([ex - 44, hy - 36, ex + 44, hy + 52], fill=MUSTARD)
        d.ellipse([ex - 15, hy - 8, ex + 15, hy + 22], fill=INK)
    # mouth grille
    for i in range(5):
        gx = hx - 96 + i * 48
        d.rounded_rectangle([gx - 13, hy + 138, gx + 13, hy + 208], radius=13, fill=INK)
    # cheek bolts
    for bx in (hx - 218, hx + 218):
        d.ellipse([bx - 20, hy + 150, bx + 20, hy + 190], fill=ORANGE, outline=INK, width=8)

    # collar / uniform trapezoid with rank stripes
    d.polygon([(hx - 250, hy + hh // 2 + 6), (hx + 250, hy + hh // 2 + 6),
               (hx + 360, hy + hh // 2 + 210), (hx - 360, hy + hh // 2 + 210)],
              fill=TEAL, outline=INK, width=18)
    d.polygon([(hx - 120, hy + hh // 2 + 6), (hx + 120, hy + hh // 2 + 6),
               (hx, hy + hh // 2 + 130)], fill=CREAM)
    star(d, hx, hy + hh // 2 + 150, 44, MUSTARD)
    for i, col in enumerate((ORANGE, MUSTARD)):
        yy = hy + hh // 2 + 168 + i * 0  # single chest stripe keeps it clean
        d.line([hx - 300, yy + 42, hx + 300, yy + 42], fill=col, width=20)

    # --- orbit swoosh across the emblem -----------------------------
    orbit = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    od = ImageDraw.Draw(orbit)
    od.ellipse([cx - 760, cy - 250, cx + 760, cy + 250], outline=ORANGE + (255,), width=30)
    orbit = orbit.rotate(18, resample=Image.BICUBIC, center=(cx, cy))
    img.alpha_composite(orbit)
    d = ImageDraw.Draw(img)
    # satellite dot on the orbit (right side, clear of the lettering)
    sx, sy = cx + 655, cy - 285
    d.ellipse([sx - 42, sy - 42, sx + 42, sy + 42], fill=CREAM, outline=INK, width=12)
    d.ellipse([sx - 16, sy - 16, sx + 16, sy + 16], fill=ORANGE)

    # --- lettering ----------------------------------------------------
    arc_text(img, "NIGHT SHIFT", cx, cy, 668, -90, 104, font(BLACK, 168), CREAM)
    arc_text(img, "OPERATOR", cx, cy, 668, 90, 88, font(BLACK, 168), MUSTARD, flip=True)
    d = ImageDraw.Draw(img)
    # side separators
    for sx in (cx - 668, cx + 668):
        star(d, sx, cy, 44, ORANGE)
    # small unit line on the collar band itself, clear of the arc type
    label = "AUTONOMOUS UNIT"
    d.text((cx + 110, cy + 512), label, font=font(MONO, 52), fill=CREAM, anchor="mm")

    out = img.convert("RGB").resize((1024, 1024), Image.LANCZOS)
    out.save("patch.png", optimize=True)
    print("patch.png", out.size)


if __name__ == "__main__":
    main()
