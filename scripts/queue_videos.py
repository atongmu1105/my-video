# -*- coding: utf-8 -*-
"""《蝉不知雪》S1-S9 图生视频无人值守队列：503/429 限速等待、task_id 落盘、断点续接。
直接用首帧托管 URL 作 first_frame。KEY 仅从环境变量读取，不落盘。
"""
import json, os, sys, time, datetime, urllib.request, urllib.error

KEY = os.environ.get("AGNES_API_KEY", "")
BASE = "https://api.agnes-ai.cn/v1"
HERE = os.path.dirname(os.path.abspath(__file__))
VID = os.path.join(HERE, "video")
os.makedirs(VID, exist_ok=True)
META = json.load(open(os.path.join(HERE, "frames_meta.json"), encoding="utf-8"))
TASKS_PATH = os.path.join(HERE, "video_tasks.json")
TASKS = json.load(open(TASKS_PATH, encoding="utf-8")) if os.path.exists(TASKS_PATH) else {}

MOTION = {
    "S1": "Cinematic extremely slow push-in on the young Chinese couple in falling snow: the young man gently raises his hand and brushes a snowflake from the young woman's hair, her eyes lowered with quiet sorrow, his expression tender yet conflicted, snowflakes drifting softly between them, warm amber lantern light flickering, cool blue snowy bokeh, hair and sleeves stirring faintly, restrained romantic melancholy, 35mm film grain, subtle natural motion, no text, no camera shake, keep the same faces and costumes.",
    "S2": "Slow cinematic horizontal camera glide across the snowy ancient stone pavilion at dusk, wind stirring snow dust off the bare branch, snowflakes drifting, the warm amber lantern swaying gently under the eaves, dark tree shadows shifting, quiet desolate stillness, 35mm film grain, no text, no people.",
    "S3": "Cinematic slow push-in on the young woman writing a poem with a brush at a low table, candlelight flickering warmly on her side profile and fingers, the brush moving gently across rice paper, a faint breath, snow drifting past the lattice window behind, contemplative tender mood, 35mm film grain, no text, keep the same face and costume.",
    "S4": "Cinematic slow pull-back following the young man from behind as he walks away into the snowy courtyard, his wide sleeve and robe hem drifting in the wind, snow swirling around his receding figure, warm lantern light at the edge, heartbreak and growing distance, 35mm film grain, no text, keep the same costume.",
    "S5": "Nearly static camera with a very subtle push toward the empty snowy pavilion, sparse snowflakes falling slowly through the still night, the bare snow-dusted cicada branch trembling faintly in the breeze, warm lantern glowing dimly, profound absence, 35mm film grain, no text, no people.",
    "S6": "Extreme slow macro cinematic push-in on the pale translucent cicada on the dark withered branch, a single snowflake slowly drifting down and gently settling onto its delicate wings, warm amber bokeh shimmering softly, cool blue snow, poetic impossible contrast, 35mm film grain, no text, no camera shake.",
    "S7": "Cinematic slow orbiting camera around the young man standing alone in falling snow, he looks back over his shoulder with restrained sorrow and slowly raises his hand to catch a snowflake, sleeve stirring, ambiguous whether he will return, warm lantern and cool blue snow, 35mm film grain, no text, keep the same face and costume.",
    "S8": "Cinematic slow pull-back on the young couple standing facing each other under the snowy pavilion eaves, a gentle distance between them, snowflakes drifting between, soft warm lantern glow and cool blue snow, dreamy soft focus, quiet reconciliation, subtle movement of hair and sleeves, 35mm film grain, no text, keep the same faces and costumes.",
    "S9": "Very slow atmospheric static shot of the snowy courtyard and pavilion at night, snow falling gently onto empty stone steps and the bare branch, warm lantern glowing softly and fading, quiet lingering stillness, 35mm film grain, no text, no people.",
}
ORDER = list(META.keys())

def wait_from(msg):
    import re
    m = re.search(r"请于\s*(\d{2}):(\d{2}):(\d{2})\s*后重试", msg)
    if not m: return None
    hh, mm, ss = map(int, m.groups())
    t = datetime.datetime.now(); tgt = t.replace(hour=hh, minute=mm, second=ss, microsecond=0)
    if tgt < t: tgt += datetime.timedelta(days=1)
    return max(1, int((tgt - t).total_seconds()) + 8)

def _req(path, payload=None, timeout=90):
    headers = {"Authorization": "Bearer " + KEY}
    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(BASE + path, data=data, method="POST" if payload is not None else "GET", headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read().decode("utf-8")

def save_tasks():
    json.dump(TASKS, open(TASKS_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

def submit(name, url):
    payload = {"model": "agnes-video-2.5-flash", "prompt": MOTION[name], "mode": "keyframe",
               "seconds": "5", "size": "720P", "first_frame": url}
    for i in range(120):
        try:
            _, text = _req("/videos", payload)
            d = json.loads(text)
            vid = d.get("id") or d.get("task_id") or d.get("video_id")
            if vid:
                TASKS[name] = {"task_id": vid, "status": "submitted"}
                save_tasks()
                print(f"[{name}] SUBMITTED {vid}", flush=True)
                return vid
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "replace")
            if i % 5 == 0:
                print(f"[{name} submit {i}] HTTP {e.code} {body[:120]}", flush=True)
            w = wait_from(body); time.sleep(min(w, 1200) if w else 20)
        except Exception as e:
            print(f"[{name} submit {i}] ERR {e}", flush=True); time.sleep(15)
    return None

def poll(name, vid, out, max_wait=1800, interval=20):
    t0 = time.time()
    while time.time() - t0 < max_wait:
        try:
            _, text = _req(f"/videos/{vid}")
            d = json.loads(text)
            status = d.get("status") or d.get("state")
            print(f"[{name}] {status} {d.get('progress')}", flush=True)
            if status in ("completed", "succeeded", "success"):
                url = (d.get("metadata") or {}).get("url") or d.get("url") or (d.get("output") or {}).get("url")
                if url:
                    with urllib.request.urlopen(url, timeout=180) as r, open(out, "wb") as f:
                        f.write(r.read())
                    TASKS[name]["status"] = "done"
                    save_tasks()
                    print(f"[{name}] OK {os.path.getsize(out)} bytes", flush=True)
                    return True
            if status in ("failed", "error", "cancelled"):
                print(f"[{name}] FAILED {text[:300]}", flush=True)
                TASKS[name]["status"] = "failed"
                save_tasks()
                return False
        except Exception as e:
            print(f"[{name} poll] ERR {e}", flush=True)
        time.sleep(interval)
    print(f"[{name}] POLL_TIMEOUT", flush=True); return False

if __name__ == "__main__":
    if not KEY: print("NO_KEY", flush=True); sys.exit(2)
    for name in ORDER:
        out = os.path.join(VID, name + ".mp4")
        if os.path.exists(out) and os.path.getsize(out) > 50000:
            print(f"[{name}] SKIP (exists)", flush=True); continue
        url = META[name]["url"]
        vid = TASKS.get(name, {}).get("task_id")
        if not vid or TASKS.get(name, {}).get("status") == "failed":
            vid = submit(name, url)
        if vid:
            poll(name, vid, out)
        time.sleep(3)
    done = [n for n in ORDER if os.path.exists(os.path.join(VID, n + ".mp4"))]
    print("QUEUE_DONE", len(done), "/", len(ORDER), done, flush=True)
