"""Printed artwork for the photoreal objects: carton faces, wrap-around labels and printed marks, drawn with Pillow.

Generic store-shelf designs in US English with US units first (no brand names, logos or trade dress). Each function
writes a PNG into `out_dir` and returns its path; objects.py maps them onto the models. Sizes follow the model in px
(about 9 texture px per model px), so text keeps the same size on screen as on a real package.
"""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONTS = {
    'black': '/usr/share/fonts/opentype/inter/Inter-Black.otf',
    'xbold': '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf',
    'bold': '/usr/share/fonts/opentype/inter/Inter-Bold.otf',
    'semi': '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf',
    'med': '/usr/share/fonts/opentype/inter/Inter-Medium.otf',
    'reg': '/usr/share/fonts/opentype/inter/Inter-Regular.otf',
    'serif': '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf',
    'serif_i': '/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf',
}
PX = 9   # texture px per model px


def font(kind, size):
    return ImageFont.truetype(FONTS[kind], int(size))


def text(d, xy, s, f, fill, anchor='mm', spacing=0):
    """Centred text; `spacing` adds tracking (letter spacing) in px, as packaging type often has."""
    if not spacing:
        d.text(xy, s, font=f, fill=fill, anchor=anchor)
        return
    widths = [f.getlength(c) for c in s]
    total = sum(widths) + spacing * (len(s) - 1)
    x = xy[0] - total / 2 if anchor[0] == 'm' else xy[0]
    for c, w in zip(s, widths):
        d.text((x, xy[1]), c, font=f, fill=fill, anchor='l' + anchor[1])
        x += w + spacing


def fit(s, kind, width, size):
    """Largest font of `kind` up to `size` whose text fits in `width`."""
    f = font(kind, size)
    while f.getlength(s) > width and size > 8:
        size *= .95; f = font(kind, size)
    return f


def print_grain(im, amount=6, seed=1):
    """Paperboard and ink are never flat: add fine fibre noise and a faint ink density wobble."""
    a = np.asarray(im).astype(np.float32)
    rng = np.random.default_rng(seed)
    h, w = a.shape[:2]
    fine = rng.normal(0, amount, (h, w, 1))
    coarse = np.asarray(Image.fromarray(rng.normal(128, 40, (h // 24 + 1, w // 24 + 1)).clip(0, 255).astype(np.uint8))
                        .resize((w, h), Image.BICUBIC)).astype(np.float32)[..., None] - 128
    a[..., :3] = (a[..., :3] + fine + coarse * amount / 30).clip(0, 255)
    return Image.fromarray(a.astype(np.uint8), im.mode)


def save(im, out_dir, name):
    os.makedirs(out_dir, exist_ok=True)
    p = os.path.join(out_dir, name + '.png'); im.save(p); return p


# ---------- baking soda carton ----------
BLUE, DEEP, RED, CREAM = (27, 79, 158), (16, 52, 112), (205, 46, 38), (250, 246, 236)


def carton(out_dir, W, D, H):
    """Faces of a 1 lb baking soda carton; W, D, H in model px. Returns {face: path}."""
    w, d, h = W * PX, D * PX, H * PX
    paths = {}
    # Front (and back): blue board, red band of uses, big stacked name, a cream panel, net weight at the bottom.
    im = Image.new('RGB', (w, h), BLUE); g = ImageDraw.Draw(im)
    g.rectangle([0, 0, w, h * .035], fill=DEEP)                            # top flap edge, printed darker
    band = (h * .1, h * .18)
    g.rectangle([0, band[0], w, band[1]], fill=RED)
    text(g, (w / 2, sum(band) / 2), 'COOKING • CLEANING • FRESHENING', fit('COOKING • CLEANING • FRESHENING', 'bold', w * .86, h * .03), CREAM, spacing=3)
    f = fit('BAKING', 'black', w * .84, h * .15)
    text(g, (w / 2, h * .29), 'BAKING', f, CREAM)
    text(g, (w / 2, h * .435), 'SODA', fit('SODA', 'black', w * .84, h * .17), CREAM)
    text(g, (w / 2, h * .53), 'Pure Sodium Bicarbonate', fit('Pure Sodium Bicarbonate', 'semi', w * .8, h * .032), (214, 228, 248))
    px0, py0, px1, py1 = w * .1, h * .6, w * .9, h * .83
    g.rounded_rectangle([px0, py0, px1, py1], radius=w * .06, fill=CREAM)
    g.rounded_rectangle([px0 + 10, py0 + 10, px1 - 10, py1 - 10], radius=w * .05, outline=RED, width=6)
    for i, s in enumerate(('Leavens baked goods', 'Freshens the fridge', 'Gentle scrub for sinks')):
        y = py0 + (py1 - py0) * (.24 + i * .26)
        g.ellipse([px0 + w * .07 - 12, y - 12, px0 + w * .07 + 12, y + 12], fill=BLUE)
        g.text((px0 + w * .12, y), s, font=fit(s, 'semi', (px1 - px0) * .78, h * .028), fill=DEEP, anchor='lm')
    g.text((w * .07, h * .93), 'NET WT 16 OZ (1 LB) 454 g', font=fit('NET WT 16 OZ (1 LB) 454 g', 'bold', w * .86, h * .03),
           fill=CREAM, anchor='lm')
    g.rectangle([0, h * .975, w, h], fill=DEEP)
    paths['front'] = paths['back'] = save(print_grain(im, seed=2), out_dir, 'carton_front')
    # Side: a Nutrition Facts panel and directions, as on a real carton.
    im = Image.new('RGB', (d, h), BLUE); g = ImageDraw.Draw(im)
    g.rectangle([0, 0, d, h * .035], fill=DEEP); g.rectangle([0, band[0], d, band[1]], fill=RED)
    text(g, (d / 2, sum(band) / 2), 'BAKING • CLEANING', fit('BAKING • CLEANING', 'bold', d * .84, h * .026), CREAM)
    nx0, ny0, nx1, ny1 = d * .1, h * .24, d * .9, h * .62
    g.rectangle([nx0, ny0, nx1, ny1], fill=(255, 255, 255)); g.rectangle([nx0, ny0, nx1, ny1], outline=(0, 0, 0), width=5)
    ink, iw = (12, 12, 12), nx1 - nx0
    g.text((nx0 + 16, ny0 + h * .03), 'Nutrition Facts', font=fit('Nutrition Facts', 'black', iw * .9, h * .04), fill=ink, anchor='lm')
    rows = [('About 756 servings per container', 'reg', .072), ('Serving size 1/8 tsp (0.6g)', 'bold', .1), ('Amount per serving', 'bold', .15),
            ('Calories 0', 'black', .2), ('Sodium 155mg   7%', 'bold', .27), ('Not a significant source of other', 'reg', .33),
            ('nutrients.', 'reg', .36)]
    for s, k, y in rows:
        g.text((nx0 + 16, ny0 + h * y), s, font=fit(s, k, iw * .9, h * .022), fill=ink, anchor='lm')
    for y, wd in ((.085, 4), (.125, 14), (.235, 8), (.3, 4)):
        g.line([nx0 + 14, ny0 + h * y, nx1 - 14, ny0 + h * y], fill=ink, width=wd)
    g.text((d * .1, h * .67), 'DIRECTIONS', font=fit('DIRECTIONS', 'black', d * .8, h * .026), fill=CREAM, anchor='lm')
    for i, s in enumerate(('Baking: use as your recipe', 'directs. Fridge: open the', 'box and place on a shelf.',
                           'Change every 30 days.', 'Store in a cool, dry place.')):
        g.text((d * .1, h * (.71 + i * .033)), s, font=fit(s, 'med', d * .82, h * .02), fill=(214, 228, 248), anchor='lm')
    for i in range(30):   # barcode
        x = d * .18 + i * d * .021
        g.rectangle([x, h * .88, x + d * (.006 + .008 * ((i * 7) % 3)), h * .955], fill=(255, 255, 255) if i == 0 else ink)
    g.rectangle([d * .14, h * .87, d * .86, h * .965], outline=(255, 255, 255), width=0)
    g.rectangle([0, h * .975, d, h], fill=DEEP)
    bc = Image.new('RGB', (int(d * .72), int(h * .095)), (255, 255, 255)); bg = ImageDraw.Draw(bc)
    for i in range(34):
        x = 14 + i * (bc.width - 28) / 34
        bg.rectangle([x, 10, x + 3 + 5 * ((i * 7) % 3), bc.height - 34], fill=ink)
    bg.text((bc.width / 2, bc.height - 16), '0 12345 67890 5', font=font('med', 22), fill=ink, anchor='mm')
    im.paste(bc, (int(d * .14), int(h * .87)))
    paths['right'] = paths['left'] = save(print_grain(im, seed=3), out_dir, 'carton_side')
    # Top: glued flaps with seams and a perforated pour tab.
    im = Image.new('RGB', (w, d), BLUE); g = ImageDraw.Draw(im)
    g.rectangle([0, d * .47, w, d * .53], fill=DEEP)
    g.line([0, d * .5, w, d * .5], fill=(9, 30, 70), width=4)                   # where the two long flaps meet
    for x in (w * .03, w * .97): g.line([x, 0, x, d], fill=(12, 40, 92), width=5)   # short flaps under them
    tx0, ty0, tx1, ty1 = w * .55, d * .12, w * .9, d * .42
    for i in range(0, 60):   # perforation dashes around the tab
        t = i / 60; per = 2 * ((tx1 - tx0) + (ty1 - ty0)); s = t * per
        if s < tx1 - tx0: x, y = tx0 + s, ty0
        elif s < tx1 - tx0 + ty1 - ty0: x, y = tx1, ty0 + s - (tx1 - tx0)
        elif s < 2 * (tx1 - tx0) + ty1 - ty0: x, y = tx1 - (s - (tx1 - tx0) - (ty1 - ty0)), ty1
        else: x, y = tx0, ty1 - (s - 2 * (tx1 - tx0) - (ty1 - ty0))
        if i % 2 == 0: g.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(10, 34, 80))
    text(g, ((tx0 + tx1) / 2, (ty0 + ty1) / 2), 'PRESS', fit('PRESS', 'black', (tx1 - tx0) * .7, d * .1), CREAM, spacing=4)
    text(g, (w * .27, d * .27), 'OPEN OTHER END', fit('OPEN OTHER END', 'bold', w * .38, d * .06), (150, 180, 225))
    paths['top'] = save(print_grain(im, seed=4), out_dir, 'carton_top')
    im = Image.new('RGB', (w, d), BLUE); paths['bottom'] = save(print_grain(im, seed=5), out_dir, 'carton_bottom')
    return paths


# ---------- wrap-around labels (u = 0.5 faces the camera; the seam is at the back) ----------
def wrap(r, h):
    """Texture size for a label of radius r and height h (model px)."""
    return int(2 * 3.14159 * r * PX), int(h * PX)


def honey_label(out_dir, r, h):
    w, hh = wrap(r, h)
    im = Image.new('RGB', (w, hh), (234, 212, 160)); g = ImageDraw.Draw(im)
    # Kraft paper with a faint honeycomb, a dark band at top and bottom.
    hx = hh * .09
    for row in range(int(hh / (hx * 1.5)) + 2):
        for col in range(int(w / (hx * 1.73)) + 2):
            cx = col * hx * 1.73 + (row % 2) * hx * .87; cy = row * hx * 1.5
            pts = [(cx + hx * np.cos(np.radians(a + 30)), cy + hx * np.sin(np.radians(a + 30))) for a in range(0, 360, 60)]
            g.polygon(pts, outline=(222, 196, 140), width=3)
    brown = (66, 36, 10)
    g.rectangle([0, 0, w, hh * .09], fill=brown); g.rectangle([0, hh * .91, w, hh], fill=brown)
    cx = w * .5
    pw = w * .22
    g.rounded_rectangle([cx - pw / 2, hh * .16, cx + pw / 2, hh * .84], radius=hh * .1, fill=(246, 232, 196), outline=brown, width=6)
    text(g, (cx, hh * .29), 'RAW & UNFILTERED', fit('RAW & UNFILTERED', 'bold', pw * .8, hh * .08), (150, 88, 20), spacing=4)
    text(g, (cx, hh * .5), 'Pure Honey', fit('Pure Honey', 'serif', pw * .9, hh * .3), brown)
    text(g, (cx, hh * .72), 'NET WT 16 OZ (1 LB) 454 g', fit('NET WT 16 OZ (1 LB) 454 g', 'semi', pw * .78, hh * .07), brown)
    for side in (-1, 1):   # side panels, mostly hidden around the curve
        x = cx + side * w * .2
        text(g, (x, hh * .42), 'Product of USA' if side < 0 else 'Grade A', fit('Product of USA', 'semi', w * .1, hh * .09), brown)
        text(g, (x, hh * .6), 'Crystallizes naturally' if side < 0 else 'Store at room temp', fit('Crystallizes naturally', 'reg', w * .12, hh * .07), brown)
    return save(print_grain(im, 5, seed=6), out_dir, 'honey_label')


def vinegar_label(out_dir, r, h):
    w, hh = wrap(r, h)
    im = Image.new('RGB', (w, hh), (252, 252, 248)); g = ImageDraw.Draw(im)
    red, ink = (196, 30, 36), (20, 24, 30)
    g.rectangle([0, 0, w, hh * .2], fill=red); g.rectangle([0, hh * .92, w, hh], fill=red)
    cx, pw = w * .5, w * .3
    text(g, (cx, hh * .1), 'DISTILLED', fit('DISTILLED', 'xbold', pw * .7, hh * .12), (255, 255, 255), spacing=10)
    text(g, (cx, hh * .33), 'WHITE', fit('WHITE', 'black', pw * .9, hh * .17), ink)
    text(g, (cx, hh * .52), 'VINEGAR', fit('VINEGAR', 'black', pw * .95, hh * .17), ink)
    g.rounded_rectangle([cx - pw * .27, hh * .64, cx + pw * .27, hh * .76], radius=hh * .06, fill=red)
    text(g, (cx, hh * .7), '5% ACIDITY', fit('5% ACIDITY', 'bold', pw * .46, hh * .08), (255, 255, 255))
    text(g, (cx, hh * .84), '32 FL OZ (1 QT) 946 mL', fit('32 FL OZ (1 QT) 946 mL', 'semi', pw * .7, hh * .065), ink)
    for side in (-1, 1):
        x = cx + side * w * .24
        for i, s in enumerate(('Diluted with water to', '5% acidity. For cooking,', 'pickling and cleaning.') if side < 0 else
                              ('Do not mix with', 'bleach or ammonia.', 'Keep tightly closed.')):
            text(g, (x, hh * (.35 + i * .1)), s, fit(s, 'med', w * .14, hh * .06), ink)
    return save(print_grain(im, 4, seed=7), out_dir, 'vinegar_label')


def spray_marks(out_dir, r, h):
    """Printed graduations on a clear spray bottle (RGBA: only the ink is opaque)."""
    w, hh = wrap(r, h)
    im = Image.new('RGBA', (w, hh), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    ink = (28, 32, 40, 255)
    x = w * .37   # the left of the front, where a scale usually sits
    for i, oz in enumerate((16, 14, 12, 10, 8, 6, 4, 2)):
        y = hh * (.08 + i * .115)
        g.line([x, y, x + (w * .035 if oz % 4 == 0 else w * .02), y], fill=ink, width=6)
        if oz % 4 == 0: g.text((x + w * .045, y), f'{oz} oz' if oz == 16 else str(oz), font=font('bold', hh * .06), fill=ink, anchor='lm')
    g.line([x, hh * .08, x, hh * .885], fill=ink, width=5)
    x2 = w * .63
    for i, ml in enumerate((500, 400, 300, 200, 100)):
        y = hh * (.08 + i * .18)
        g.line([x2 - w * .03, y, x2, y], fill=ink, width=6)
        g.text((x2 - w * .04, y), f'{ml} mL' if ml == 500 else str(ml), font=font('bold', hh * .05), fill=ink, anchor='rm')
    g.line([x2, hh * .08, x2, hh * .8], fill=ink, width=5)
    return save(im.filter(ImageFilter.GaussianBlur(.6)), out_dir, 'spray_marks')


# ---------- butter wrapper ----------
def butter_wrap(out_dir, L, D, H):
    """Faces of a waxed-paper butter wrapper (L long, D deep, H tall in model px): tablespoon marks on top, the name
    on the front, as on a US quarter-pound stick."""
    l, d, h = int(L * PX), int(D * PX), int(H * PX)
    paper, blue, gold = (250, 249, 243), (24, 62, 140), (196, 150, 40)
    paths = {}
    im = Image.new('RGB', (l, d), paper); g = ImageDraw.Draw(im)
    step = l / 4.4   # the wrapper covers about 4 of the stick's 8 tablespoons
    for i in range(5):
        x = l - (i + .3) * step
        g.line([x, d * .08, x, d * .5], fill=blue, width=7)
        text(g, (x, d * .68), f'{8 - i} TBSP' if i else '8 TBSP', fit('8 TBSP', 'bold', step * .8, d * .13), blue)
        if i < 4:
            xm = x - step / 2; g.line([xm, d * .08, xm, d * .3], fill=blue, width=4)
    g.rectangle([0, d * .9, l, d], fill=gold)
    paths['top'] = save(print_grain(im, 3, seed=11), out_dir, 'butter_top')
    im = Image.new('RGB', (l, h), paper); g = ImageDraw.Draw(im)
    g.rectangle([0, 0, l, h * .1], fill=gold); g.rectangle([0, h * .9, l, h], fill=gold)
    text(g, (l * .55, h * .4), 'SALTED BUTTER', fit('SALTED BUTTER', 'black', l * .8, h * .3), blue, spacing=4)
    text(g, (l * .55, h * .7), 'NET WT 4 OZ (113 g)', fit('NET WT 4 OZ (113 g)', 'semi', l * .6, h * .15), blue)
    paths['front'] = paths['back'] = save(print_grain(im, 3, seed=12), out_dir, 'butter_front')
    im = Image.new('RGB', (d, h), paper)
    paths['right'] = paths['left'] = paths['bottom'] = save(print_grain(im, 3, seed=13), out_dir, 'butter_plain')
    return paths
