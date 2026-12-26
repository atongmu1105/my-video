# -*- coding: utf-8 -*-
"""按我的想法设计封面：细宋体大字距 + 底部渐变 + 克制排版，电影海报感。"""
from PIL import Image, ImageDraw, ImageFont
import os

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, "cover_base.jpg")
OUT = "D:/新建文件夹/2026-12-26-11-46-05/蝉不知雪_封面_设计版.jpg"
FONT_SONG = r"C:/Windows/Fonts/STSONG.TTF"
FONT_KAI = r"C:/Windows/Fonts/STKAITI.TTF"
FONT_DENG = r"C:/Windows/Fonts/Dengl.ttf"

im = Image.open(BASE).convert("RGBA")
W, H = im.size

# 1) 底部渐变遮罩（y=840..1280，透明->深色），让文字清晰、有电影感
overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
od = ImageDraw.Draw(overlay)
y0 = 840
for y in range(y0, H):
    a = int(205 * ((y - y0) / (H - y0)) ** 0.9)
    od.line([(0, y), (W, y)], fill=(8, 12, 20, a))
im = Image.alpha_composite(im, overlay)

draw = ImageDraw.Draw(im)

def draw_spaced(text, font, cx, y, spacing, fill, shadow=True):
    """逐字绘制，控制字距，居中。"""
    widths = [draw.textlength(ch, font=font) for ch in text]
    total = sum(widths) + spacing * (len(text) - 1)
    x = cx - total / 2
    for ch, w in zip(text, widths):
        if shadow:
            draw.text((x + 1, y + 2), ch, font=font, fill=(0, 0, 0, 130))
        draw.text((x, y), ch, font=font, fill=fill)
        x += w + spacing
    return y + max(widths)

# 2) 主标题「蝉不知雪」：细宋体，大字距，放下方不压人脸
f_title = ImageFont.truetype(FONT_SONG, 82)
draw_spaced("蝉不知雪", f_title, W / 2, 985, 34, (255, 250, 242, 245))

# 3) 细分隔线
draw.line([(W / 2 - 60, 1102), (W / 2 + 60, 1102)], fill=(255, 240, 210, 150), width=1)

# 4) 副标题「梦里有你」：细宋体小字大字距
f_sub = ImageFont.truetype(FONT_SONG, 30)
draw_spaced("梦里有你", f_sub, W / 2, 1124, 18, (235, 225, 205, 210))

# 5) 左下角标（与成片一致）
f_corner = ImageFont.truetype(FONT_KAI, 22)
draw.text((28, H - 58), "阿童木木  ·  国风歌单", font=f_corner, fill=(255, 255, 255, 220),
          stroke_width=1, stroke_fill=(0, 0, 0, 100))

im.convert("RGB").save(OUT, quality=94)
print("saved", OUT, os.path.getsize(OUT), "bytes")
