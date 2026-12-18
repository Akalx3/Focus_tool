"""生成应用图标：桌面端 exe 用 .ico，安卓用各密度 png

主题：灵能百分百「小酒窝」——墨黑底 + 灵能绿光晕 + 纸白贴纸边 + 玫红错位印刷阴影。
素材源：tools/icon_src.png（192×192 小酒窝头像，透明圆底）。
"""
import os
import math
from PIL import Image, ImageDraw, ImageEnhance, ImageChops

OUT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(OUT, "icon_src.png")
S = 1024


def make():
    src = Image.open(SRC).convert("RGBA")

    # ---- 墨黑圆角底板 + 微渐变 ----
    bg = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    grad = Image.new("RGBA", (S, S))
    gd = ImageDraw.Draw(grad)
    top, bot = (9, 11, 15), (13, 20, 17)
    for y in range(S):
        t = y / (S - 1)
        gd.line([(0, y), (S, y)], fill=(int(top[0] + (bot[0] - top[0]) * t),
                                       int(top[1] + (bot[1] - top[1]) * t),
                                       int(top[2] + (bot[2] - top[2]) * t), 255))
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, S - 1, S - 1], radius=int(S * 0.235), fill=255)
    bg.paste(grad, (0, 0), mask)

    # ---- 灵能绿径向光晕（限制在底板内）----
    ga = Image.new("L", (S, S), 0)
    pix = ga.load()
    cx = cy = S // 2
    for y in range(0, S, 2):
        for x in range(0, S, 2):
            r = math.hypot(x - cx, y - cy) / (S * 0.5)
            v = max(0.0, 1.0 - r)
            a = int(150 * (v ** 2.2))
            if a:
                for dy in (0, 1):
                    for dx in (0, 1):
                        if y + dy < S and x + dx < S:
                            pix[x + dx, y + dy] = a
    green = Image.new("RGBA", (S, S), (166, 255, 63, 255))
    green.putalpha(Image.composite(ga, Image.new("L", (S, S), 0), mask))
    bg.alpha_composite(green)

    # ---- 外圈漫画网点 ----
    dots = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dd = ImageDraw.Draw(dots)
    step = 46
    for gy in range(0, S, step):
        for gx in range(0, S, step):
            r = math.hypot(gx - S / 2, gy - S / 2)
            if r > S * 0.46:
                rad = max(0, min(5, int(5 - (S * 0.46 - r) / 10)))
                if rad > 0:
                    dd.ellipse([gx - rad, gy - rad, gx + rad, gy + rad], fill=(166, 255, 63, 70))
    dots.putalpha(Image.composite(dots.split()[3], Image.new("L", (S, S), 0), mask))
    bg.alpha_composite(dots)

    # ---- 小酒窝头像 + 纸白贴纸边 + 玫红错位阴影 ----
    size = int(S * 0.72)
    char = src.resize((size, size), Image.LANCZOS)
    char = ImageEnhance.Sharpness(char).enhance(1.25)
    char = ImageEnhance.Color(char).enhance(1.08)

    pad = int(S * 0.035)
    x0 = (S - size) // 2
    ring_m = Image.new("L", (S, S), 0)
    ImageDraw.Draw(ring_m).ellipse([x0 - pad, x0 - pad, x0 + size + pad, x0 + size + pad], fill=255)

    shift = Image.new("L", (S, S), 0)
    shift.paste(ring_m, (14, 16))
    sh = Image.new("RGBA", (S, S), (255, 46, 131, 255))
    sh.putalpha(shift.point(lambda v: int(v * 0.85)))
    bg.alpha_composite(sh)

    ring = Image.new("RGBA", (S, S), (247, 241, 226, 255))
    ring.putalpha(ring_m)
    bg.alpha_composite(ring)
    bg.alpha_composite(char, (x0, x0))
    return bg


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
