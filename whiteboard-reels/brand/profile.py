import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
E='/home/user/whiteboard-video/Matteoikarieth96_whiteboard-video-skill'
OUT='/home/user/ai-content-studio/whiteboard-reels/brand'
S=2160  # draw at 2x, save 1080
board=Image.open(E+'/assets/boards/whiteboard-1080x1920.png').convert('RGB').crop((80,440,1000,1360)).resize((S,S),Image.LANCZOS)
rng=np.random.default_rng(3)
def marker(paths, color, w):
    """Dry-erase marker: thick round strokes, slightly streaky ink, soft edge."""
    m=Image.new('L',(S,S),0); d=ImageDraw.Draw(m)
    for pts in paths:
        d.line(pts,fill=255,width=w,joint='curve')
        for p in (pts[0],pts[-1]): d.ellipse([p[0]-w/2,p[1]-w/2,p[0]+w/2,p[1]+w/2],fill=255)
    return m
def text_mask(s, fsize, xy):
    m=Image.new('L',(S,S),0); f=ImageFont.truetype(E+'/assets/fonts/Caveat.ttf',fsize)
    ImageDraw.Draw(m).text(xy,s,font=f,fill=255,anchor='mm',stroke_width=6,stroke_fill=255); return m
def ink(base, m, color):
    a=np.asarray(m.filter(ImageFilter.GaussianBlur(1.6))).astype(np.float32)/255
    streak=cv2.resize(rng.normal(1,.06,(S//10,S//40)).astype(np.float32),(S,S),interpolation=cv2.INTER_CUBIC)
    a=np.clip(a*np.clip(streak,.88,1.04)*.97,0,1)[...,None]
    b=np.asarray(base).astype(np.float32); c=np.array(color,np.float32)
    return Image.fromarray((b*(1-a)+c*a).clip(0,255).astype(np.uint8))
cx=S/2
# house: roof, walls, door, window, chimney
H=[[(cx-430,830),(cx,430),(cx+430,830)],
   [(cx-330,760),(cx-330,1260),(cx+330,1260),(cx+330,760)],
   [(cx-90,1260),(cx-90,1040),(cx+90,1040),(cx+90,1260)],
   [(cx+170,550),(cx+170,440),(cx+260,440),(cx+260,640)]]
img=ink(board, marker(H,(25,28,35),46), (25,28,35))
win=[[(cx+140,880),(cx+270,880),(cx+270,1010),(cx+140,1010),(cx+140,880)],[(cx+205,880),(cx+205,1010)],[(cx+140,945),(cx+270,945)]]
img=ink(img, marker(win,0,20),(25,28,35))
img=ink(img, marker([[(cx-260,960),(cx-200,1030),(cx-60,860)]],0,40),(35,140,75))  # green check on the wall
img=ink(img, text_mask('HOME TIPS',330,(cx,1560)),(25,90,190))
img=ink(img, marker([[(cx-560,1760),(cx-200,1790),(cx+200,1785),(cx+560,1750)]],0,30),(210,50,45))  # red underline
out=img.resize((1080,1080),Image.LANCZOS); out.save(OUT+'/profile-1080.png')
c=out.copy(); mk=Image.new('L',(1080,1080),0); ImageDraw.Draw(mk).ellipse([0,0,1079,1079],fill=255)
bg=Image.new('RGB',(1080,1080),(240,242,245)); bg.paste(c,mask=mk); bg.resize((360,360),Image.LANCZOS).save('/tmp/claude-0/-home-user/4572be72-8d3a-54ec-b6fb-60897b7fc3cc/scratchpad/profile-circle.png')
