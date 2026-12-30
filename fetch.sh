#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

fetch_one() {
  IFS=$'\t' read -r sum repo commit source target <<< "$1"
  mkdir -p "$(dirname "$target")"
  curl -fsSL --retry 3 "https://raw.githubusercontent.com/$repo/$commit/$source" -o "$target"
  echo "$sum  $target" | shasum -a 256 -c - > /dev/null || { echo "does not match: $target" >&2; exit 1; }
}
export -f fetch_one

tr '\n' '\0' < sources.tsv | xargs -0 -P 6 -n 1 bash -c 'fetch_one "$1"' _
echo "fetched $(wc -l < sources.tsv | tr -d ' ') files"
