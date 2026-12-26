#!/usr/bin/env bash
# 一键把 MV 资产库推送到 GitHub（自动建仓 + 处理远端已有文件）
#
# 前提：一个可写仓库的 Personal Access Token（classic，勾 repo）。
#   export GITHUB_TOKEN=ghp_xxxxxxxxxxxx
# 或写进工作区根目录 .env：  GITHUB_TOKEN=ghp_xxxxxxxxxxxx
#
# 用法：
#   bash scripts/push_to_github.sh                    # 默认 atongmu1105/my-video
#   bash scripts/push_to_github.sh atongmu1105/mv-assets
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$HERE/.." && pwd)"                 # repo_assets
WORKSPACE="$(cd "$ROOT/../.." && pwd)"         # 工作区根（.env 所在）
REPO_FULL="${1:-atongmu1105/my-video}"
OWNER="${REPO_FULL%%/*}"
REPO="${REPO_FULL##*/}"

# 读取 token：环境变量优先，其次工作区根 .env
if [[ -z "${GITHUB_TOKEN:-}" && -f "$WORKSPACE/.env" ]]; then
  GITHUB_TOKEN="$(grep -E '^GITHUB_TOKEN=' "$WORKSPACE/.env" | head -1 | cut -d= -f2- | tr -d '\r" ')" || true
fi

if [[ -z "${GITHUB_TOKEN:-}" ]]; then
  echo "✗ 未找到 GITHUB_TOKEN"
  echo "  export GITHUB_TOKEN=ghp_xxx   或写进 $WORKSPACE/.env"
  exit 1
fi

api() { curl -sf -H "Authorization: token $GITHUB_TOKEN" -H "Accept: application/vnd.github+json" "$@"; }

echo "▶ 校验 token…"
LOGIN="$(api https://api.github.com/user | python -c "import sys,json;print(json.load(sys.stdin)['login'])")" \
  || { echo "✗ token 无效"; exit 1; }
echo "  ✓ 登录为 $LOGIN"

echo "▶ 检查/创建仓库 $REPO_FULL …"
if api "https://api.github.com/repos/$OWNER/$REPO" >/dev/null 2>&1; then
  echo "  ✓ 仓库已存在"
else
  api -X POST https://api.github.com/user/repos \
    -H "Content-Type: application/json" \
    -d "{\"name\":\"$REPO\",\"private\":false,\"auto_init\":false,\"description\":\"蝉不知雪 MV 制作资产库：开源中文字体/脚本/歌词/文档\"}" >/dev/null \
    || { echo "✗ 建仓失败（检查 token 的 repo 权限）"; exit 1; }
  echo "  ✓ 仓库已创建"
fi

echo "▶ 准备本地 git…"
cd "$ROOT"
if [[ ! -d .git ]]; then
  git init -q -b main
  git config user.name "${GIT_USER_NAME:-$LOGIN}"
  git config user.email "${GIT_USER_EMAIL:-$LOGIN@users.noreply.github.com}"
fi
cat > .gitignore <<'GI'
__pycache__/
*.pyc
.env
*.key
GI
git add -A
git commit -q -m "assets: 蝉不知雪 MV 制作资产库（字体/脚本/歌词/文档）" || echo "  (无变更)"

REMOTE="https://x-access-token:$GITHUB_TOKEN@github.com/$OWNER/$REPO.git"
git remote set-url origin "$REMOTE" 2>/dev/null || git remote add origin "$REMOTE"

echo "▶ 同步远端已有提交…"
if git ls-remote --exit-code --heads origin main >/dev/null 2>&1; then
  git fetch -q origin main
  # 远端已有内容（如 README）：以本地为准做无关历史合并，避免 non-fast-forward
  git merge -q --allow-unrelated-histories -s ours FETCH_HEAD -m "merge: 保留本地资产库" 2>/dev/null \
    || echo "  (合并跳过，尝试变基)"
fi

echo "▶ 推送…"
git push -u origin main

echo "✓ 完成： https://github.com/$OWNER/$REPO"
