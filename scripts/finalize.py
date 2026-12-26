# -*- coding: utf-8 -*-
"""第3步：在已合成的 base.mp4 上烧录标题/角标/歌词字幕 + 铺原曲。"""
import os, subprocess, sys

FF = r"C:/Users/Administrator.DESKTOP-DNNLAR2/.workbuddy/binaries/python/versions/3.13.12/Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v9.0.2.exe"
HERE = os.path.dirname(os.path.abspath(__file__))
AUDIO = r"C:/Users/Administrator.DESKTOP-DNNLAR2/Downloads/蝉不知雪.mp3"
OUT = os.path.join(HERE, "蝉不知雪_MV_竖版.mp4")
DUR = 51.20
FPS = 24

def esc(p): return p.replace("\\", "/").replace(":", "\\:")
FONT = r"C\:/Windows/Fonts/STXINGKA.TTF"
FONT2 = r"C\:/Windows/Fonts/STKAITI.TTF"
tf = "title.txt"
cf = "corner.txt"
# 全部用相对文件名，cwd=HERE，避免 Windows 盘符冒号被 ass 滤镜误解析
vf = (
    f"fps={FPS},"
    f"drawtext=fontfile='{FONT}':textfile='{tf}':fontsize=92:fontcolor=white:"
    f"borderw=2:bordercolor=black@0.5:x=(w-text_w)/2:y=130:"
    f"alpha='if(lt(t,0.35),0,if(lt(t,0.8),(t-0.35)/0.45,if(lt(t,3.4),1,if(lt(t,3.9),(3.9-t)/0.5,0))))',"
    f"drawtext=fontfile='{FONT2}':textfile='{cf}':fontsize=22:fontcolor=white@0.85:"
    f"borderw=1:bordercolor=black@0.4:x=28:y=h-58,"
    f"ass=lyrics.ass"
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
