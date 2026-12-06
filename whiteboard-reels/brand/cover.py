"""Facebook cover for Home Tips Board: 1640x624, marker text on the Cycles whiteboard with photoreal objects.
Key text stays in the centre 1100 px, which phones show after cropping the sides."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
E = '/home/user/whiteboard-video/Matteoikarieth96_whiteboard-video-skill'
OUT = '/home/user/ai-content-studio/whiteboard-reels/brand'
W, H, X = 1640, 624, 2   # draw at 2x
SW, SH = W * X, H * X
board = Image.open(E + '/assets/boards/whiteboard-1080x1920.png').convert('RGB').crop((60, 300, 1020, 665)).resize((SW, SH), Image.LANCZOS)
rng = np.random.default_rng(5)
FONT = E + '/assets/fonts/Caveat.ttf'


def ink(base, m, color):
    a = np.asarray(m.filter(ImageFilter.GaussianBlur(1.6))).astype(np.float32) / 255
    streak = cv2.resize(rng.normal(1, .06, (SH // 10, SW // 40)).astype(np.float32), (SW, SH), interpolation=cv2.INTER_CUBIC)
    a = np.clip(a * np.clip(streak, .88, 1.04) * .97, 0, 1)[..., None]
    b = np.asarray(base).astype(np.float32)
    return Image.fromarray((b * (1 - a) + np.array(color, np.float32) * a).clip(0, 255).astype(np.uint8))


def write(img, s, size, xy, color):
    m = Image.new('L', (SW, SH), 0)
    ImageDraw.Draw(m).text(xy, s, font=ImageFont.truetype(FONT, size), fill=255, anchor='mm', stroke_width=size // 60, stroke_fill=255)
    return ink(img, m, color)


def line(img, pts, w, color):
    m = Image.new('L', (SW, SH), 0); ImageDraw.Draw(m).line(pts, fill=255, width=w, joint='curve')
    return ink(img, m, color)


def place(img, kind, cx, by, h):
    """Paste a photoreal sprite with its bottom (contact shadow) at by and object height about h px."""
    sp = Image.open(f'{E}/assets/objects/{kind}.webp').convert('RGBA')
    box = sp.getbbox(); sp = sp.crop(box)
    k = h / sp.height; sp = sp.resize((int(sp.width * k), int(h)), Image.LANCZOS)
    img.paste(sp, (int(cx - sp.width / 2), int(by - sp.height)), sp)
    return img


cx = SW / 2
img = write(board, 'Home Tips that Work', 250, (cx, SH * .36), (25, 28, 35))
img = line(img, [(cx - 760, SH * .53), (cx - 200, SH * .555), (cx + 300, SH * .55), (cx + 760, SH * .52)], 22, (210, 50, 45))
img = write(img, 'Cleaning • Kitchen • Safety', 120, (cx, SH * .67), (25, 90, 190))
img = write(img, 'New Reels Mon, Wed & Fri', 96, (cx, SH * .82), (35, 140, 75))
img = img.convert('RGBA')
for kind, x, h in (('glass', .075, 300), ('lemon', .18, 120), ('lemonHalf', .815, 105), ('mug', .925, 210)):
    img = place(img, kind, SW * x, SH * .84, h * X)   # h: object height in final px
img = img.convert('RGB').resize((W, H), Image.LANCZOS)
img.save(OUT + '/cover-1640x624.png')
