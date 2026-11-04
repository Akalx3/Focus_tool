"""生成应用图标：桌面临 exe 用 .ico，安卓用各密度 png"""
import os
from PIL import Image, ImageDraw

OUT = os.path.dirname(os.path.abspath(__file__))
S = 1024

def make():
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # 背景圆角方块 + 竖向渐变
    grad = Image.new("RGBA", (S, S))
    gd = ImageDraw.Draw(grad)
    top, bot = (109, 135, 255), (66, 92, 232)
    for y in range(S):
        t = y / (S - 1)
        gd.line([(0, y), (S, y)], fill=(int(top[0]+(bot[0]-top[0])*t),
                                       int(top[1]+(bot[1]-top[1])*t),
                                       int(top[2]+(bot[2]-top[2])*t), 255))
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, S-1, S-1], radius=int(S*0.235), fill=255)
    img.paste(grad, (0, 0), mask)

    # 白色表盘
    cx, cy, r = S*0.5, S*0.52, S*0.29
    d.ellipse([cx-r, cy-r, cx+r, cy+r], outline=(255, 255, 255, 255), width=int(S*0.055))
    # 指针
    d.line([cx, cy, cx, cy - r*0.58], fill=(255, 255, 255, 255), width=int(S*0.045))
    d.line([cx, cy, cx + r*0.44, cy + r*0.18], fill=(255, 255, 255, 255), width=int(S*0.045))
    d.ellipse([cx-S*0.028, cy-S*0.028, cx+S*0.028, cy+S*0.028], fill=(255, 255, 255, 255))
    # 走神标记（橙色小点）
    ox, oy, orr = S*0.775, S*0.225, S*0.105
    d.ellipse([ox-orr, oy-orr, ox+orr, oy+orr], fill=(255, 138, 76, 255),
              outline=(255, 255, 255, 255), width=int(S*0.018))
    return img

img = make()
img.save(os.path.join(OUT, "icon.png"))
img.save(os.path.join(OUT, "icon.ico"),
         sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
# 安卓各密度
DENS = {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}
for name, size in DENS.items():
    dirp = os.path.normpath(os.path.join(OUT, "..", "android", "app", "src", "main", "res", "mipmap-" + name))
    os.makedirs(dirp, exist_ok=True)
    img.resize((size, size), Image.LANCZOS).save(os.path.join(dirp, "ic_launcher.png"))
print("icons generated")
