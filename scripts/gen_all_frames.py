# -*- coding: utf-8 -*-
"""《蝉不知雪》S1-S9 首帧统一重出：全部以 man_1/woman_1 定妆照为人物参考，空镜不传参考。
无裁图、全片一张脸。KEY 仅从环境变量读取，不落盘。
"""
import base64, json, os, sys, time, datetime, urllib.request, urllib.error

KEY = os.environ.get("AGNES_API_KEY", "")
BASE = "https://api.agnes-ai.cn/v1"
ROOT = "D:/新建文件夹/2026-12-26-11-46-05/.mv_chanyuexue"
HERE = os.path.join(ROOT, "shots")
FR = os.path.join(HERE, "frames")
M = os.path.join(HERE, "asset_man.jpg")
F = os.path.join(HERE, "asset_woman.jpg")
os.makedirs(FR, exist_ok=True)

S = (
    "Photorealistic cinematic live-action film still, vertical 9:16, 35mm anamorphic lens, "
    "shallow depth of field, natural realistic skin texture, subtle 35mm film grain, "
    "modern youthful guofeng Chinese historical romance aesthetic, moody atmospheric lighting "
    "with warm amber lantern glow and cool blue-grey snowy night contrast, soft falling snow, "
    "restrained elegant costumes, romantic melancholy, editorial movie composition, "
    "no text, no subtitle, no watermark, no logo."
)

SHOTS = {
    "S1": ([M, F],
        "Intimate cinematic close-up two-shot of the same young Chinese couple from the references: "
        "the young man in a dark ink-black scholar robe with dark jade hair crown gently raises his "
        "hand to brush a snowflake from the young woman's hair, her ivory-white hanfu and golden "
        "hairpin, their faces close, her eyes lowered with quiet sorrow, his expression tender yet "
        "conflicted, snowflakes drifting between them, warm amber lantern glow on their faces, cool "
        "blue snowy bokeh behind, generous negative space in the upper third for a title, same faces "
        "and costumes as references. " + S),
    "S2": ([],
        "Medium wide shot of an ancient Chinese stone pavilion (changting) at snowy dusk, "
        "a bare branch heavy with snow beside it, wind stirring snow dust and dark bare tree shadows, "
        "warm amber lantern glowing under the eaves, cold blue snowy night, quiet and still, "
        "completely empty of people, no figures. " + S),
    "S3": ([F],
        "Medium close-up of the same young Chinese woman from the reference (ivory-white hanfu, "
        "long black hair half-up with delicate golden hairpin, gentle refined features): she sits by a "
        "low table writing a poem on rice paper with a brush, candlelight flickering warmly on her "
        "side profile and fingers, snow visible through a lattice window behind, contemplative and "
        "tender, only the woman in frame, same face and costume as reference. " + S),
    "S4": ([M],
        "Medium wide shot from behind of the same young Chinese man from the reference (ink-black "
        "scholar robe, long black hair tied with dark carved jade hair crown): he turns away and walks "
        "off into the snowy courtyard, his wide sleeve and robe hem drifting in the wind, back turned "
        "and not looking back, warm lantern light at the edge, cold blue snow swallowing his figure, "
        "only the man in frame, same costume as reference, heartbreak and distance. " + S),
    "S5": ([],
        "Wide shot of the empty ancient pavilion in a snowy night, sparse snowflakes falling in "
        "the unnatural stillness, a bare cicada-branch dusted with snow in the foreground, "
        "warm lantern dimly glowing, completely empty of people, no figures, profound longing and "
        "absence. " + S),
    "S6": ([],
        "Extreme macro poetic close-up: a single pale translucent cicada resting on a dark withered "
        "branch while one snowflake gently settles onto its delicate wings — the impossible meeting "
        "of summer insect and winter snow, warm amber bokeh and cool blue snow, shallow focus, "
        "symbolic guofeng imagery, no people, no text. " + S),
    "S7": ([M],
        "Medium close-up of the same young Chinese man from the reference (ink-black scholar robe, "
        "long black hair tied with dark jade hair crown): he stands alone in falling snow, looking "
        "back over his shoulder with restrained sorrow and reaches out one hand to catch a snowflake, "
        "ambiguous whether he will return, warm lantern on one side, cold blue snow around, only the "
        "man in frame, same face and costume as reference. " + S),
    "S8": ([M, F],
        "Cinematic medium two-shot of the same young Chinese couple from the references: the woman "
        "in ivory-white hanfu with golden hairpin and the man in ink-black robe with dark hair crown "
        "stand facing each other under the snowy pavilion eaves, a gentle distance between them, "
        "softly lit by warm lantern and cool blue snow, dreamy soft focus, quiet reconciliation, no "
        "touching, same faces and costumes as references. " + S),
    "S9": ([],
        "Wide atmospheric closing shot of the snowy ancient courtyard and pavilion at night, "
        "snow falling gently onto empty stone steps and a bare branch, warm lantern glowing softly, "
        "fading quiet, generous negative space in the upper third, completely empty of people, "
        "no figures, no text. " + S),
}

def b64(p):
    return "data:image/jpeg;base64," + base64.b64encode(open(p, "rb").read()).decode("ascii")

def wait_from(msg):
    import re
    m = re.search(r"请于\s*(\d{2}):(\d{2}):(\d{2})\s*后重试", msg)
    if not m: return None
    hh, mm, ss = map(int, m.groups())
    t = datetime.datetime.now(); tgt = t.replace(hour=hh, minute=mm, second=ss, microsecond=0)
    if tgt < t: tgt += datetime.timedelta(days=1)
    return max(1, int((tgt - t).total_seconds()) + 8)

def gen(name, refs, prompt):
    payload = {"model": "agnes-image-2.5-flash", "prompt": prompt, "size": "720x1280", "n": 1,
               "extra_body": {"response_format": "url"}}
    if refs:
        payload["extra_body"]["image"] = [b64(p) for p in refs]
    data = json.dumps(payload).encode("utf-8")
    for i in range(12):
        req = urllib.request.Request(BASE + "/images/generations", data=data, method="POST",
            headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=240) as r:
                res = json.loads(r.read().decode("utf-8"))
            url = res["data"][0]["url"]
            out = os.path.join(FR, name + ".jpg")
            with urllib.request.urlopen(url, timeout=180) as r, open(out, "wb") as f:
                f.write(r.read())
            print("OK", name, "refs=", len(refs), os.path.getsize(out), "bytes", flush=True)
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
    for n, (refs, p) in SHOTS.items():
        u = gen(n, refs, p)
        if u: meta[n] = {"url": u, "prompt": p, "refs": [os.path.basename(r) for r in refs]}
        json.dump(meta, open(os.path.join(HERE, "frames_meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        time.sleep(2)
    print("ALL_FRAMES_DONE", list(meta.keys()), flush=True)
