#!/usr/bin/env python3
"""Side-by-side comparison images: Inkbolt reference (left) vs Inkshot/Godot (right).

Single pair:
    python3 tools/sbs.py <inkbolt img> <godot img> <out.jpg> [--title "..."] [--crop x,y,w,h]

Several pairs stacked into one sheet:
    python3 tools/sbs.py --grid <out.jpg> pairA_inkbolt pairA_godot pairB_inkbolt pairB_godot ...
                         [--title "..."] [--titles "row 1|row 2|..."] [--crop x,y,w,h]

Options
    --title T        text in the header bar (single pair) / sheet title (grid)
    --titles A|B|C   per-row captions for --grid (default: file name of the left image)
    --crop x,y,w,h   crop BOTH sides to the same region before scaling. Values are fractions
                     0..1 of each image's own width/height (x,y = top-left corner).
    --width N        total output width in px (default 1800, hard maximum 1800)
    --height N       force the per-side image height (default: as tall as fits the width)
    --diff           append a third panel: absolute per-pixel difference x4 (sides are resized
                     to the same size first; only meaningful for same-camera shots)
    --quality N      JPEG quality (default 90)

Both sides are scaled to the same height. Left is always labelled INKBOLT, right INKSHOT.
The output is JPEG unless the out path ends in .png.
"""
import argparse
import os
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFont

MAX_W = 1800
PAD = 8          # gap between panels / outer margin
LABEL_H = 30     # label strip above each panel
TITLE_H = 34     # title bar
BG = (18, 18, 20)
LABEL_L = (255, 196, 64)    # INKBOLT label colour
LABEL_R = (96, 208, 255)    # INKSHOT label colour
LABEL_D = (255, 120, 120)   # DIFF label colour
TEXT = (235, 235, 235)

_FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/Library/Fonts/Arial Bold.ttf",
]


def font(size):
    for p in _FONT_CANDIDATES:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    try:
        return ImageFont.load_default(size)
    except TypeError:
        return ImageFont.load_default()


def parse_crop(s):
    if not s:
        return None
    try:
        x, y, w, h = [float(v) for v in s.split(",")]
    except Exception:
        sys.exit("--crop wants x,y,w,h as fractions 0..1, e.g. --crop 0.5,0.4,0.5,0.6")
    x = min(max(x, 0.0), 1.0)
    y = min(max(y, 0.0), 1.0)
    w = min(max(w, 0.0), 1.0 - x)
    h = min(max(h, 0.0), 1.0 - y)
    if w <= 0 or h <= 0:
        sys.exit("--crop region is empty")
    return (x, y, w, h)


def load(path, crop):
    if not os.path.exists(path):
        sys.exit("sbs.py: missing image: %s" % path)
    im = Image.open(path).convert("RGB")
    if crop:
        x, y, w, h = crop
        W, H = im.size
        box = (int(round(x * W)), int(round(y * H)),
               int(round((x + w) * W)), int(round((y + h) * H)))
        im = im.crop(box)
    return im


def fit_height(im, h):
    w = max(1, int(round(im.width * h / float(im.height))))
    if (w, h) == im.size:
        return im
    return im.resize((w, h), Image.LANCZOS)


def diff_panel(a, b):
    b2 = b.resize(a.size, Image.LANCZOS) if b.size != a.size else b
    d = ImageChops.difference(a, b2)
    return d.point(lambda v: min(255, v * 4))


def build_row(left, right, total_w, want_diff, force_h, caption, left_name, right_name):
    """Return one row image: [caption bar] + labels + panels, exactly total_w wide."""
    n = 3 if want_diff else 2
    avail = total_w - PAD * (n + 1)
    # widths at height 1 -> pick the height that makes all panels fill the width
    ar_l = left.width / float(left.height)
    ar_r = right.width / float(right.height)
    ar_sum = ar_l + ar_r + (ar_l if want_diff else 0.0)
    h = int(avail / ar_sum)
    # never upscale past the larger source unless a height was forced
    h = min(h, max(left.height, right.height))
    if force_h:
        h = min(int(force_h), int(avail / ar_sum))
    h = max(h, 16)
    L = fit_height(left, h)
    R = fit_height(right, h)
    panels = [(L, "INKBOLT", LABEL_L, left_name), (R, "INKSHOT", LABEL_R, right_name)]
    if want_diff:
        panels.append((diff_panel(L, R), "DIFF x4", LABEL_D, ""))
    cap_h = TITLE_H if caption else 0
    row_h = cap_h + LABEL_H + h + PAD
    row = Image.new("RGB", (total_w, row_h), BG)
    dr = ImageDraw.Draw(row)
    if caption:
        dr.rectangle([0, 0, total_w, cap_h - 1], fill=(40, 40, 46))
        dr.text((PAD + 2, 6), caption, font=font(19), fill=TEXT)
    used = sum(p[0].width for p in panels) + PAD * (n - 1)
    x = (total_w - used) // 2
    f_lab = font(18)
    f_small = font(12)
    for im, label, col, name in panels:
        y0 = cap_h
        dr.text((x + 2, y0 + 5), label, font=f_lab, fill=col)
        if name:
            lw = dr.textlength(label, font=f_lab)
            nm = name
            maxw = im.width - lw - 20
            while nm and dr.textlength(nm, font=f_small) > maxw:
                nm = nm[1:]
            if nm != name and nm:
                nm = "…" + nm[1:]
            dr.text((x + lw + 12, y0 + 10), nm, font=f_small, fill=(150, 150, 156))
        row.paste(im, (x, y0 + LABEL_H))
        dr.rectangle([x - 1, y0 + LABEL_H - 1, x + im.width, y0 + LABEL_H + im.height], outline=col)
        x += im.width + PAD
    return row


def save(img, out, quality):
    d = os.path.dirname(os.path.abspath(out))
    os.makedirs(d, exist_ok=True)
    if out.lower().endswith(".png"):
        img.save(out)
    else:
        img.save(out, "JPEG", quality=quality, optimize=True)


def main():
    ap = argparse.ArgumentParser(description="Inkbolt (left) vs Inkshot (right) side-by-side",
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    ap.add_argument("images", nargs="*")
    ap.add_argument("--grid", metavar="OUT", help="stack several pairs; remaining args are pairs")
    ap.add_argument("--title", default="")
    ap.add_argument("--titles", default="", help="per-row captions for --grid, separated by |")
    ap.add_argument("--crop", default="")
    ap.add_argument("--width", type=int, default=MAX_W)
    ap.add_argument("--height", type=int, default=0)
    ap.add_argument("--diff", action="store_true")
    ap.add_argument("--quality", type=int, default=90)
    a = ap.parse_args()

    total_w = max(320, min(MAX_W, a.width))
    crop = parse_crop(a.crop)

    if a.grid:
        out = a.grid
        imgs = a.images
        if len(imgs) < 2 or len(imgs) % 2:
            sys.exit("--grid wants an even number of images: inkbolt1 godot1 inkbolt2 godot2 ...")
        pairs = [(imgs[i], imgs[i + 1]) for i in range(0, len(imgs), 2)]
        caps = a.titles.split("|") if a.titles else []
    else:
        if len(a.images) != 3:
            sys.exit("usage: sbs.py <inkbolt img> <godot img> <out.jpg> [--title T] [--crop x,y,w,h]\n"
                     "       sbs.py --grid <out.jpg> a1 a2 b1 b2 ...")
        pairs = [(a.images[0], a.images[1])]
        out = a.images[2]
        caps = []

    rows = []
    for i, (lp, rp) in enumerate(pairs):
        if a.grid:
            cap = caps[i] if i < len(caps) and caps[i] else os.path.splitext(os.path.basename(lp))[0]
        else:
            cap = ""
        rows.append(build_row(load(lp, crop), load(rp, crop), total_w, a.diff, a.height, cap,
                              os.path.basename(lp), os.path.basename(rp)))

    title = a.title
    head_h = TITLE_H + 4 if title else PAD
    H = head_h + sum(r.height for r in rows)
    sheet = Image.new("RGB", (total_w, H), BG)
    dr = ImageDraw.Draw(sheet)
    if title:
        dr.rectangle([0, 0, total_w, TITLE_H + 3], fill=(60, 44, 20))
        dr.text((PAD + 2, 7), title, font=font(21), fill=(255, 236, 190))
    y = head_h
    for r in rows:
        sheet.paste(r, (0, y))
        y += r.height
    save(sheet, out, a.quality)
    print("%s  %dx%d  (%d pair%s)" % (out, sheet.width, sheet.height, len(pairs), "" if len(pairs) == 1 else "s"))


if __name__ == "__main__":
    main()
