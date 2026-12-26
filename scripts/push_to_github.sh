#!/usr/bin/env bash
# 一键把 MV 资产库推送到 GitHub
#
# 前提：设置一个可写仓库的 Personal Access Token。
#   export GITHUB_TOKEN=ghp_xxxxxxxxxxxx
# 或写进项目根 .env：  GITHUB_TOKEN=ghp_xxxxxxxxxxxx
#
# 用法：
#   bash scripts/push_to_github.sh
#   bash scripts/push_to_github.sh atongmu1105/mv-assets
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$HERE/.." && pwd)"
REPO_FULL="${1:-atongmu1105/my-video}"
OWNER="${REPO_FULL%%/*}"
REPO="${REPO_FULL##*/}"

# 读取 token：环境变量优先，其次项目根 .env
if [[ -z "${GITHUB_TOKEN:-}" ]]; then
  ENVFILE="$(cd "$ROOT/.." && pwd)/.env"
  if [[ -f "$ENVFILE" ]]; then
    GITHUB_TOKEN="$(grep -E '^GITHUB_TOKEN=' "$ENVFILE" | head -1 | cut -d= -f2- | tr -d '\r"')" || true
  fi
fi

if [[ -z "${GITHUB_TOKEN:-}" ]]; then
  echo "✗ 未找到 GITHUB_TOKEN"
  echo "  export GITHUB_TOKEN=ghp_xxx   或写进 $(cd "$ROOT/.." && pwd)/.env"
  exit 1
fi

echo "▶ 校验 token…"
curl -sf -H "Authorization: token $GITHUB_TOKEN" https://api.github.com/user \
  | python -c "import sys,json;d=json.load(sys.stdin);print('  ✓ 登录为',d['login'])" \
  || { echo "✗ token 无效"; exit 1; }

echo "▶ 准备仓库 $REPO_FULL"
cd "$ROOT"

if [[ ! -d .git ]]; then
  git init -q -b main
  git config user.name "${GIT_USER_NAME:-atongmu1105}"
  git config user.email "${GIT_USER_EMAIL:-atongmu1105@users.noreply.github.com}"
fi

cat > .gitignore <<'GI'
__pycache__/
*.pyc
.env
*.key
GI

git add -A
git commit -q -m "assets: 蝉不知雪 MV 制作资产库（字体/脚本/歌词/文档）" || echo "  (无变更)"

echo "▶ 推送…"
git push -u "https://x-access-token:$GITHUB_TOKEN@github.com/$OWNER/$REPO.git" main

echo "✓ 完成： https://github.com/$OWNER/$REPO"
