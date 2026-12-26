# -*- coding: utf-8 -*-
"""《蝉不知雪》竖版9:16合成：9镜真·图生视频 + 淡化转场 + 标题/角标/歌词字幕 + 原曲。"""
import os, subprocess, sys

FF = r"C:/Users/Administrator.DESKTOP-DNNLAR2/.workbuddy/binaries/python/versions/3.13.12/Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v9.0.2.exe"
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "video")
NORM = os.path.join(HERE, "norm")
os.makedirs(NORM, exist_ok=True)
FPS, W, H = 24, 720, 1280
AUDIO = r"C:/Users/Administrator.DESKTOP-DNNLAR2/Downloads/蝉不知雪.mp3"
OUT = os.path.join(HERE, "蝉不知雪_MV_竖版.mp4")
DUR = 51.20

# (镜名, t0, t1) 按音量包络分段
SHOTS = [
    ("S1", 0.0, 3.5),
    ("S2", 3.5, 9.0),
    ("S3", 9.0, 14.5),
    ("S4", 14.5, 20.0),
    ("S5", 20.0, 28.5),
    ("S6", 28.5, 34.0),
    ("S7", 34.0, 40.0),
    ("S8", 40.0, 48.5),
    ("S9", 48.5, 51.2),
]
XF = 0.4  # 转场时长；8次共吃掉3.2s，末镜补足

def run(cmd, cwd=None):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode != 0:
        print("ERR:", " ".join(cmd)[:400])
        print(p.stderr[-1500:])
        sys.exit(1)

# 1) 每段归一：9:16裁切 + 慢放铺满时间窗 + 统一微调配色
for idx, (name, t0, t1) in enumerate(SHOTS):
    src = os.path.join(SRC, name + ".mp4")
    out = os.path.join(NORM, name + ".mp4")
    if not os.path.exists(src):
        print("MISSING", src); sys.exit(1)
    dur = t1 - t0
    if idx == len(SHOTS) - 1:
        dur += XF * (len(SHOTS) - 1)
    vf = (f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
          f"setpts=PTS*{dur/5.0:.4f},fps={FPS},"
          f"eq=contrast=1.03:saturation=0.98:brightness=0,format=yuv420p")
    cmd = [FF, "-y", "-hide_banner", "-loglevel", "error",
           "-stream_loop", "-1", "-i", src,
           "-vf", vf, "-t", f"{dur:.3f}", "-r", str(FPS),
           "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p", "-an", out]
    run(cmd)
    print("norm", name, round(dur, 2), flush=True)

# 2) 0.4s 淡化蒙太奇拼接
cmd = [FF, "-y", "-hide_banner", "-loglevel", "error"]
for name, *_ in SHOTS:
    cmd += ["-i", os.path.join(NORM, name + ".mp4")]
durs = [t1 - t0 for _, t0, t1 in SHOTS]
durs[-1] += XF * (len(SHOTS) - 1)
fc, prev, acc = [], "0:v", durs[0]
for i in range(1, len(SHOTS)):
    off = acc - XF
    lbl = f"x{i}"
    fc.append(f"[{prev}][{i}:v]xfade=transition=fade:duration={XF}:offset={off:.3f}[{lbl}]")
    prev, acc = lbl, acc + durs[i] - XF
fc.append(f"[{prev}]format=yuv420p[vout]")
cmd += ["-filter_complex", ";".join(fc), "-map", "[vout]",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        os.path.join(HERE, "base.mp4")]
run(cmd)
print("base done", round(acc, 2), flush=True)

# 3) 烧录标题/角标/歌词字幕 + 铺原曲
def esc(p): return p.replace("\\", "/").replace(":", "\\:")
FONT = r"C\:/Windows/Fonts/STXINGKA.TTF"
FONT2 = r"C\:/Windows/Fonts/STKAITI.TTF"
tf = esc(os.path.join(HERE, "title.txt"))
cf = esc(os.path.join(HERE, "corner.txt"))
ass = os.path.join(HERE, "lyrics.ass")
vf = (
    f"fps={FPS},"
    f"drawtext=fontfile='{FONT}':textfile='{tf}':fontsize=92:fontcolor=white:"
    f"borderw=2:bordercolor=black@0.5:x=(w-text_w)/2:y=130:"
    f"alpha='if(lt(t,0.35),0,if(lt(t,0.8),(t-0.35)/0.45,if(lt(t,3.4),1,if(lt(t,3.9),(3.9-t)/0.5,0))))',"
    f"drawtext=fontfile='{FONT2}':textfile='{cf}':fontsize=22:fontcolor=white@0.85:"
    f"borderw=1:bordercolor=black@0.4:x=28:y=h-58,"
    "ass=lyrics.ass"
)
cmd = [FF, "-y", "-hide_banner", "-loglevel", "warning",
       "-i", os.path.join(HERE, "base.mp4"), "-i", AUDIO,
       "-vf", vf, "-map", "0:v:0", "-map", "1:a:0",
       "-t", f"{DUR:.3f}", "-shortest",
       "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
       "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT]
run(cmd, cwd=HERE)
print("DONE", OUT, os.path.getsize(OUT), "bytes", flush=True)
