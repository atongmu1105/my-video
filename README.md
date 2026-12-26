# 蝉不知雪 MV · 制作资产库

抖音竖版国风 AI 音乐 MV 的可复用资产。用于《蝉不知雪》这一支，也作为后续国风歌单系列的制作底座。

## 目录结构

```
assets/fonts/              开源中文字体（TTF 原件 + SHA256 校验 + base64 离线镜像）
scripts/                   制作脚本
  fetch_fonts.py           一键恢复字体（CDN 优先，失败自动用离线镜像）
  push_to_github.sh        一键回传本仓库到 GitHub
  gen_frames.py            首帧生成
  gen_all_frames.py        全片分镜首帧生成
  gen_portraits.py         人物定妆图
  queue_videos.py          视频生成队列（Agnes 图生视频）
  compose.py               分镜归一 + 转场 + 合成 base
  finalize.py              烧标题/角标/歌词 + 铺原曲
  finalize_clean.py        净版（无标题、无歌词）
lyrics/                    逐句歌词源
  lyrics.ass               ASS 字幕（男女声分色）
  title.txt / corner.txt   标题与角标文案
docs/                      设计稿与发布包装
  蝉不知雪_抖音MV设计稿.md
  蝉不知雪_抖音发布包装包.md
  抖音MV引流诊断与方案.md
  本地开源MV方案.md
  免费视频生成平台清单.md
reference_mv/              用户参考 MV 拆解（去重后 4 条独立样本）
  参考MV_拆解与复用指南.md   逐条拆解 + 故事情节/人物对白复用逻辑
  keyframes/                 4 条时间轴关键帧 + 四片对照总览
```

## 快速开始

```bash
# 1. 恢复字体
python scripts/fetch_fonts.py --dir fonts

# 2. 合成成片
python scripts/compose.py
python scripts/finalize.py        # 带标题+歌词
python scripts/finalize_clean.py  # 净版

# 3. 生成封面
python scripts/make_cover.py
```

## 字体清单与授权

全部为 **SIL Open Font License 1.1** 或等价免费商用授权，可直接用于商业发布与二次创作。

| 文件 | 字体 | 授权 | 定位 |
|---|---|---|---|
| `ZCOOLXiaoWei-Regular.ttf` | 站酷小薇 | OFL | 细明体，副标题/正文，最雅 |
| `ZCOOLQingKeHuangYou-Regular.ttf` | 站酷庆科黄油 | OFL | 圆体，醒目可爱 |
| `MaShanZheng-Regular.ttf` | 马善政楷书 | OFL | 毛笔楷书，主标题首选 |
| `ZhiMangXing-Regular.ttf` | 志莽行书 | OFL | 手写行书 |
| `LongCang-Regular.ttf` | 龙藏 | OFL | 手写行楷，本项目封面用 |
| `LiuJianMaoCao-Regular.ttf` | 柳建毛草 | OFL | 草书 |
| `ZCOOLKuaiLe-Regular.ttf` | 站酷快乐 | OFL | 圆体活泼风 |

## 封面排版结论

本项目最终选定 **龙藏（LongCang）手写行书 + 金色渐变 + 柔光外晕 + 顶部排版**：

- 标题四字放画面上方天空区，不压男女主面部
- 底部叠深色渐变只留角标（`阿童木木 · 国风歌单`）
- 主色暗蓝雪夜 + 暖灯点，金字做视觉焦点
- 副标题「梦里有你」用站酷小薇细明体，字距拉开

脚本：`scripts/make_cover.py`

## API Key

所有 key 从**项目根目录 `.env`** 读取，不入库：

```
ZHIPU_API_KEY=xxx
AGNES_API_KEY=xxx
GITHUB_TOKEN=ghp_xxx
```

读取方式：`from load_keys import get_key; key = get_key("ZHIPU_API_KEY")`

## 回传 GitHub

```bash
export GITHUB_TOKEN=ghp_xxx
bash scripts/push_to_github.sh atongmu1105/my-video
```
