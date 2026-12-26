# -*- coding: utf-8 -*-
"""《蝉不知雪》男女主独立定妆照（资产卡），不裁图，纯文生图。
KEY 仅从环境变量读取，不落盘。
"""
import json, os, sys, time, datetime, urllib.request, urllib.error

KEY = os.environ.get("AGNES_API_KEY", "")
BASE = "https://api.agnes-ai.cn/v1"
ROOT = "D:/新建文件夹/2026-12-26-11-46-05/.mv_chanyuexue"
HERE = os.path.join(ROOT, "shots", "portraits")
os.makedirs(HERE, exist_ok=True)

BASE_STYLE = (
    "Photorealistic cinematic live-action film still, vertical 9:16, 85mm portrait lens, "
    "shallow depth of field, natural realistic skin texture, subtle 35mm film grain, "
    "modern youthful guofeng Chinese historical romance aesthetic, moody atmospheric lighting "
    "with warm amber lantern glow on one side and cool blue-grey snowy night on the other, "
    "soft falling snow bokeh behind, single person only, no other people, "
    "clean sharp focus on face, no text, no subtitle, no watermark, no logo."
)

SHOTS = {
    "man_1": (
        "Upper-body portrait of a handsome young Chinese man in a dark ink-black scholar hanfu robe "
        "with cream inner collar, long black hair neatly tied up with a dark carved jade hair crown, "
        "a few loose strands at his temples, refined sharp facial features, straight brows, deep "
        "restrained eyes, calm melancholic expression looking slightly off-camera, snow dusting his "
        "hair and shoulders, warm lantern light grazing his cheek. " + BASE_STYLE
    ),
    "man_2": (
        "Three-quarter portrait of a handsome young Chinese man in a dark ink-black scholar robe, "
        "long black hair tied with a dark hair crown, elegant slender face, gentle sorrowful gaze "
        "directed toward the camera, one hand slightly raised, falling snowflakes catching warm "
        "amber lantern light, snowy night courtyard blurred behind. " + BASE_STYLE
    ),
    "woman_1": (
        "Upper-body portrait of a beautiful young Chinese woman in an ivory-white hanfu robe with "
        "delicate embroidered collar, long black hair half-up secured with a small golden ornate "
        "hairpin, soft loose bangs framing her face, gentle refined features, luminous calm eyes "
        "lowered with quiet sorrow, snow dusting her hair and shoulders, warm lantern light on one "
        "side of her face. " + BASE_STYLE
    ),
    "woman_2": (
        "Three-quarter portrait of a beautiful young Chinese woman in an ivory-white hanfu, long "
        "black hair half-up with a golden hairpin, delicate oval face, tender melancholic gaze "
        "slightly off-camera, a faint snowflake near her cheek, warm amber lantern glow and cool "
        "blue snowy bokeh behind, snowy ancient pavilion blurred. " + BASE_STYLE
    ),
}

def wait_from(msg):
    import re
    m = re.search(r"请于\s*(\d{2}):(\d{2}):(\d{2})\s*后重试", msg)
    if not m: return None
    hh, mm, ss = map(int, m.groups())
    t = datetime.datetime.now(); tgt = t.replace(hour=hh, minute=mm, second=ss, microsecond=0)
    if tgt < t: tgt += datetime.timedelta(days=1)
    return max(1, int((tgt - t).total_seconds()) + 8)

def gen(name, prompt):
    payload = {"model": "agnes-image-2.5-flash", "prompt": prompt, "size": "720x1280", "n": 1,
               "extra_body": {"response_format": "url"}}
    data = json.dumps(payload).encode("utf-8")
    for i in range(12):
        req = urllib.request.Request(BASE + "/images/generations", data=data, method="POST",
            headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=240) as r:
                res = json.loads(r.read().decode("utf-8"))
            url = res["data"][0]["url"]
            out = os.path.join(HERE, name + ".jpg")
            with urllib.request.urlopen(url, timeout=180) as r, open(out, "wb") as f:
                f.write(r.read())
            print("OK", name, os.path.getsize(out), "bytes", flush=True)
            return url
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "replace")
            print(f"[{name} {i}] HTTP {e.code} {body[:200]}", flush=True)
            w = wait_from(body); time.sleep(min(w, 1200) if w else 15)
        except Exception as e:
            print(f"[{name} {i}] ERR {e}", flush=True); time.sleep(12)
    return None

if __name__ == "__main__":
    if not KEY: print("NO_KEY", flush=True); sys.exit(2)
    meta = {}
    for n, p in SHOTS.items():
        u = gen(n, p)
        if u: meta[n] = {"url": u, "prompt": p}
        json.dump(meta, open(os.path.join(HERE, "meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        time.sleep(2)
    print("DONE", list(meta.keys()), flush=True)
