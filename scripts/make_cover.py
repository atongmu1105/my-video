# -*- coding: utf-8 -*-
"""《蝉不知雪》封面定稿生成器（D 版）。

龙藏手写行书「蝉不知雪」+ 金色渐变 + 柔光外晕，放画面上方天空区不压人脸，
副标题「梦里有你」用站酷小薇细明体，左下角「阿童木木 · 国风歌单」角标。

可选疑问句钩子版：--question，底部加「他到底回没回头？」（华文宋体，无缺字）。

用法：
    python make_cover.py                 # D 版定稿
    python make_cover.py --question      # D 版 + 疑问句钩子
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FONTS = os.path.join(ROOT, "assets", "fonts")
BASE = os.path.join(HERE, "cover_base.jpg")
OUT_DIR = os.path.dirname(os.path.dirname(ROOT))

QUESTION = "--question" in sys.argv


def grad_gold(w, h):
    g = Image.new("RGB", (w, h), (255, 255, 255))
    d = ImageDraw.Draw(g)
    for i in range(w):
        t = i / max(1, w - 1)
        d.line([(i, 0), (i, h)], fill=(int(250 - 32 * t), int(230 - 60 * t), int(182 - 76 * t)))
    return g


def gold_layer(mask, W, H):
    g = grad_gold(W, H).convert("RGBA")
    out = Image.new("RGBA", (W, H))
    out.paste(g, (0, 0), mask)
    return out


def spaced(d, txt, font, sp, y, W, fill, shadow=None):
    ws = [d.textlength(ch, font=font) for ch in txt]
    tot = sum(ws) + sp * (len(txt) - 1)
    x = W / 2 - tot / 2
    for ch, w in zip(txt, ws):
        if shadow:
            d.text((x + 1, y + 2), ch, font=font, fill=shadow)
        d.text((x, y), ch, font=font, fill=fill)
        x += w + sp


def main():
    f_longcang = os.path.join(FONTS, "LongCang-Regular.ttf")
    f_xiaowei = os.path.join(FONTS, "ZCOOLXiaoWei-Regular.ttf")
    if not os.path.exists(BASE):
        raise SystemExit("缺少底图 cover_base.jpg（从 base.mp4 的 S1 帧抽）")

    base = Image.open(BASE).convert("RGBA")
    W, H = base.size
    im = base.copy()

    # 顶部压暗
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    y_end = int(H * 0.34)
    for y in range(0, y_end):
        a = int(96 * (1 - (y / float(y_end)) ** 1.5))
        od.line([(0, y), (W, y)], fill=(4, 8, 16, a))
    im = Image.alpha_composite(im, ov)

    # 顶部金字标题
    f = ImageFont.truetype(f_longcang, 152)
    ytitle = int(H * 0.055)
    ws = [f.getlength(ch) for ch in "蝉不知雪"]
    sp = 20
    tot = sum(ws) + sp * 3
    x = (W - tot) / 2
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    for ch, w in zip("蝉不知雪", ws):
        md.text((x, ytitle), ch, font=f, fill=255)
        x += w + sp
    sh = mask.filter(ImageFilter.GaussianBlur(9))
    glow = Image.new("RGBA", (W, H), (255, 206, 138, 0))
    glow.putalpha(sh.point(lambda v: int(v * 0.75)))
    im = Image.alpha_composite(im, glow)
    im = Image.alpha_composite(im, gold_layer(mask, W, H))

    d = ImageDraw.Draw(im)
    fs = ImageFont.truetype(f_xiaowei, 34)
    spaced(d, "梦里有你", fs, 20, ytitle + 178, W, (244, 231, 205, 242), (0, 0, 0, 165))

    if QUESTION:
        ov2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od2 = ImageDraw.Draw(ov2)
        y0 = int(H * 0.82)
        for y in range(y0, H):
            a = int(185 * ((y - y0) / float(H - y0)) ** 0.85)
            od2.line([(0, y), (W, y)], fill=(4, 8, 16, a))
        im = Image.alpha_composite(im, ov2)
        d = ImageDraw.Draw(im)
        fq = ImageFont.truetype("C:/Windows/Fonts/STSONG.TTF", 36)
        spaced(d, "他到底回没回头？", fq, 8, int(H * 0.878), W, (246, 238, 220, 245), (0, 0, 0, 180))
        d.line([(W / 2 - 40, int(H * 0.878) + 54), (W / 2 + 40, int(H * 0.878) + 54)],
               fill=(226, 196, 140, 150), width=1)

    fc = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", 22)
    d.text((28, H - 54), "阿童木木  ·  国风歌单", font=fc,
           fill=(255, 255, 255, 228), stroke_width=1, stroke_fill=(0, 0, 0, 125))

    im = ImageEnhance.Sharpness(im.convert("RGB")).enhance(1.15)
    name = "蝉不知雪_封面_疑问句版.jpg" if QUESTION else "蝉不知雪_封面_设计版.jpg"
    out = os.path.join(OUT_DIR, name)
    im.save(out, quality=95)
    print("saved", out, os.path.getsize(out), "bytes")

    if not QUESTION:
        im2 = im.resize((1080, 1920), Image.LANCZOS)
        out2 = os.path.join(OUT_DIR, "蝉不知雪_封面_设计版_1080x1920.jpg")
        im2.save(out2, quality=95)
        print("saved", out2, os.path.getsize(out2), "bytes")


if __name__ == "__main__":
    main()
