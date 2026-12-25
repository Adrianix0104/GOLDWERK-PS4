#!/usr/bin/env python3
"""Original GOLDWERK icon and launch screen. Requires Pillow."""
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont

app = Path(sys.argv[1])
out = app / "sce_sys"
out.mkdir(exist_ok=True)
font = app / "data/fonts/Roboto-Bold.ttf"

def render(w, h):
    # Original graphic: open gold ring and horizontal inward bar, on velvet-brown background.
    im = Image.new("RGB", (w, h))
    pixels = im.load()
    for y in range(h):
        for x in range(w):
            strength = max(0, 1-(((x-w/2)/w)**2+((y-h*.4)/h)**2)**.5*2)
            pixels[x,y] = tuple(int(a+b*strength) for a,b in [(16,33),(14,24),(12,15)])
    d = ImageDraw.Draw(im)
    size = int(h*.30)
    cx, cy = w//2, int(h*.40)
    d.arc((cx-size//2, cy-size//2, cx+size//2, cy+size//2), 35, 330, fill="#e8bd68", width=max(4,size//10))
    d.line([(cx, cy), (cx+size//2, cy), (cx+size//2, cy+size//4)], fill="#e8bd68", width=max(4,size//10), joint="curve")
    d.text((w/2,h*.67), "GOLDWERK", font=ImageFont.truetype(str(font),int(h*.09)), fill="#f7f0e2",anchor="mm")
    d.text((w/2,h*.78), "BROWSER", font=ImageFont.truetype(str(font),int(h*.043)), fill="#e8bd68",anchor="mm")
    return im

render(512,512).save(out/"icon0.png")
render(1920,1080).save(out/"pic1.png")
print("GOLDWERK artwork generated.")
