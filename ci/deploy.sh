#!/usr/bin/env bash
# Deploys a built folder to one Cloudflare Pages project (direct upload, so no Cloudflare build minutes are used).
# Usage: ci/deploy.sh <pages-project> <folder> [git-sha]
# Needs CLOUDFLARE_API_TOKEN and CLOUDFLARE_ACCOUNT_ID in the environment (Jenkins injects them from credentials).
set -euo pipefail
project="${1:?pages project name}"; dir="${2:?folder to deploy}"; sha="${3:-}"
: "${CLOUDFLARE_API_TOKEN:?missing CLOUDFLARE_API_TOKEN}"; : "${CLOUDFLARE_ACCOUNT_ID:?missing CLOUDFLARE_ACCOUNT_ID}"
[ -f "$dir/en/index.html" ] || { echo "no built site in $dir" >&2; exit 1; }
# Pin wrangler so a deploy today and a deploy in six months behave the same. Update deliberately.
WRANGLER_VERSION="${WRANGLER_VERSION:-4}"
# Pages treats the "production" branch of a project as live, so every deploy here goes to the project's production branch.
npx --yes "wrangler@${WRANGLER_VERSION}" pages deploy "$dir" \
  --project-name "$project" --branch main --commit-hash "${sha:-unknown}" --commit-dirty=true
