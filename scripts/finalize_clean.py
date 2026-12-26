# -*- coding: utf-8 -*-
"""净版：只保留「阿童木木 · 国风歌单」角标 + 原曲，去掉歌词字幕与封面大字。"""
import os, subprocess, sys

FF = r"C:/Users/Administrator.DESKTOP-DNNLAR2/.workbuddy/binaries/python/versions/3.13.12/Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v9.0.2.exe"
HERE = os.path.dirname(os.path.abspath(__file__))
AUDIO = r"C:/Users/Administrator.DESKTOP-DNNLAR2/Downloads/蝉不知雪.mp3"
OUT = os.path.join(HERE, "蝉不知雪_MV_竖版_净版.mp4")
DUR = 51.20
FPS = 24

FONT2 = r"C\:/Windows/Fonts/STKAITI.TTF"
# 仅角标
vf = (
    f"fps={FPS},"
    f"drawtext=fontfile='{FONT2}':textfile='corner.txt':fontsize=22:fontcolor=white@0.85:"
    f"borderw=1:bordercolor=black@0.4:x=28:y=h-58"
)
cmd = [FF, "-y", "-hide_banner", "-loglevel", "warning",
       "-i", "base.mp4", "-i", AUDIO,
       "-vf", vf, "-map", "0:v:0", "-map", "1:a:0",
       "-t", f"{DUR:.3f}", "-shortest",
       "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
       "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT]
p = subprocess.run(cmd, cwd=HERE, capture_output=True, text=True, encoding="utf-8", errors="replace")
if p.returncode != 0:
    print("ERR", p.stderr[-2000:]); sys.exit(1)
print("DONE", OUT, os.path.getsize(OUT), "bytes", flush=True)
