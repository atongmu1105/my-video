# -*- coding: utf-8 -*-
"""一键恢复中文字体。

优先从上游 CDN 下载并按 SHA256 校验；若网络不通，
自动改用仓库内 base64 离线镜像还原（assets/fonts/mirror/*.b64）。

用法：
    python scripts/fetch_fonts.py            # 恢复到 ./fonts
    python scripts/fetch_fonts.py --dir D:/some/fonts
"""
import argparse
import base64
import hashlib
import json
import os
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FONTS_DIR = os.path.join(ROOT, "assets", "fonts")
MIRROR_DIR = os.path.join(FONTS_DIR, "mirror")
SUMS = os.path.join(FONTS_DIR, "SHA256SUMS.json")

# 上游直链（均为 Google Fonts / LXGW 官方仓库，可商用）
SOURCES = {
    "ZCOOLXiaoWei-Regular.ttf":
        "https://cdn.jsdelivr.net/gh/google/fonts@main/ofl/zcoolxiaowei/ZCOOLXiaoWei-Regular.ttf",
    "ZCOOLQingKeHuangYou-Regular.ttf":
        "https://cdn.jsdelivr.net/gh/google/fonts@main/ofl/zcoolqingkehuangyou/ZCOOLQingKeHuangYou-Regular.ttf",
    "MaShanZheng-Regular.ttf":
        "https://cdn.jsdelivr.net/gh/google/fonts@main/ofl/mashanzheng/MaShanZheng-Regular.ttf",
    "ZhiMangXing-Regular.ttf":
        "https://cdn.jsdelivr.net/gh/google/fonts@main/ofl/zhimangxing/ZhiMangXing-Regular.ttf",
    "LongCang-Regular.ttf":
        "https://cdn.jsdelivr.net/gh/google/fonts@main/ofl/longcang/LongCang-Regular.ttf",
    "LiuJianMaoCao-Regular.ttf":
        "https://cdn.jsdelivr.net/gh/google/fonts@main/ofl/liujianmaocao/LiuJianMaoCao-Regular.ttf",
    "ZCOOLKuaiLe-Regular.ttf":
        "https://cdn.jsdelivr.net/gh/google/fonts@main/ofl/zcoolkuaile/ZCOOLKuaiLe-Regular.ttf",
}

UA = {"User-Agent": "Mozilla/5.0"}


def load_sums():
    if not os.path.exists(SUMS):
        return {}
    with open(SUMS, "r", encoding="utf-8") as f:
        return json.load(f)


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def from_network(name, url, dest):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=90) as r:
        data = r.read()
    with open(dest, "wb") as f:
        f.write(data)
    return data


def from_mirror(name, dest):
    b64 = os.path.join(MIRROR_DIR, name + ".b64")
    if not os.path.exists(b64):
        return None
    with open(b64, "r", encoding="ascii") as f:
        data = base64.b64decode(f.read())
    with open(dest, "wb") as f:
        f.write(data)
    return data


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=os.path.join(ROOT, "fonts"),
                    help="字体输出目录")
    args = ap.parse_args()
    outdir = os.path.abspath(args.dir)
    os.makedirs(outdir, exist_ok=True)

    sums = load_sums()
    ok = fail = 0

    for name, url in SOURCES.items():
        dest = os.path.join(outdir, name)
        expected = sums.get(name, {}).get("sha256")

        if os.path.exists(dest) and expected and sha256_of(dest) == expected:
            print("[skip] %-34s 已存在且校验通过" % name)
            ok += 1
            continue

        data = None
        try:
            data = from_network(name, url, dest)
            print("[net ] %-34s 下载完成" % name)
        except Exception as e:
            print("[warn] %-34s 下载失败(%s)，尝试离线镜像" % (name, type(e).__name__))
            try:
                data = from_mirror(name, dest)
                if data is not None:
                    print("[mirr] %-34s 离线镜像还原" % name)
            except Exception as e2:
                print("[fail] %-34s 镜像也失败: %s" % (name, e2))

        if data is None:
            fail += 1
            continue

        if expected:
            got = hashlib.sha256(data).hexdigest()
            if got != expected:
                print("[FAIL] %-34s SHA256 不匹配" % name)
                fail += 1
                continue
        ok += 1

    print("\n完成：成功 %d / 失败 %d，输出目录 %s" % (ok, fail, outdir))
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())
