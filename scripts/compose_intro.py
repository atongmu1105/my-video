# -*- coding: utf-8 -*-
"""把 D 版封面（或疑问句钩子版）作为电影片头叠进用户字幕版《蝉不知雪》MV。

用法：
    python compose_intro.py             # D 版纯封面片头（默认）
    python compose_intro.py --question  # D 版 + 底部「他到底回没回头？」疑问句钩子

方案：封面图作为开头叠加层，停留后淡出露出正片首帧；
音频完全沿用字幕版原曲（copy），字幕与唱句零错位，总时长不变。
"""
import os
import subprocess
import sys

FF = r"C:\Users\Administrator.DESKTOP-DNNLAR2\.workbuddy\binaries\python\versions\3.13.12\Lib\site-packages\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v9.0.2.exe"
ROOT = "D:/新建文件夹/2026-12-26-11-46-05"
SUB_VIDEO = os.path.join(ROOT, "12月26日.mp4")   # 用户自己加字幕的版本

QUESTION = "--question" in sys.argv
if QUESTION:
    COVER = os.path.join(ROOT, "蝉不知雪_封面_疑问句版.jpg")
    OUT = os.path.join(ROOT, "蝉不知雪_MV_竖版_片头疑问句版.mp4")
else:
    COVER = os.path.join(ROOT, "蝉不知雪_封面_设计版.jpg")
    OUT = os.path.join(ROOT, "蝉不知雪_MV_竖版_片头字幕版.mp4")

# 片头时长与淡出参数
INTRO = 1.6       # 封面覆盖总时长（秒），需在第一句手写字幕出现前淡尽
HOLD = 0.6        # 完全显示封面（秒）
FADE_OUT = INTRO - HOLD   # 1.0s 淡出到正片首帧
FADE_IN = 0.30    # 整片开头从黑淡入

cmd = [
    FF, "-y",
    "-i", SUB_VIDEO,
    "-loop", "1", "-framerate", "30", "-t", str(INTRO), "-i", COVER,
    "-filter_complex",
    "[1:v]format=rgba,fade=t=out:st=%.2f:d=%.2f:alpha=1[cover];"
    "[0:v][cover]overlay=0:0:eof_action=pass,fade=t=in:st=0:d=%.2f[v]"
    % (HOLD, FADE_OUT, FADE_IN),
    "-map", "[v]", "-map", "0:a",
    "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
    "-r", "30", "-c:a", "copy", "-movflags", "+faststart",
    OUT,
]
print("RUN:", " ".join(cmd), flush=True)
r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="ignore")
print(r.stdout[-2000:], flush=True)
if r.returncode != 0:
    sys.exit(r.returncode)
print("OK", OUT, os.path.getsize(OUT), "bytes", flush=True)
