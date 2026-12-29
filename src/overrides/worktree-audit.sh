#!/usr/bin/env bash
set -euo pipefail

base=""
if [[ ${1:-} == -b || ${1:-} == --base ]]; then
    base=${2:?provide a base ref}
    shift 2
fi
cd -- "${1:-.}"
if [[ -z $base ]]; then
    base=$(git symbolic-ref --quiet --short refs/remotes/origin/HEAD || true)
fi
[[ -n $base ]] || { echo "Specify a local base with -b" >&2; exit 2; }
base_sha=$(git rev-parse --verify --end-of-options "$base^{commit}")
printf 'MERGED\tSTATUS\tWORKTREE\n'
git worktree list --porcelain -z | while IFS= read -r -d '' record; do
    [[ $record == "worktree "* ]] || continue
    path=${record#worktree }
    merged=unknown
    status=unknown
    if [[ -d $path ]] && head=$(git -C "$path" rev-parse --verify HEAD); then
        if git merge-base --is-ancestor "$head" "$base_sha"; then
            merged=yes
        elif [[ $? -eq 1 ]]; then
            merged=no
        fi
        if changes=$(GIT_OPTIONAL_LOCKS=0 git -C "$path" status --porcelain --ignored --untracked-files=normal); then
            if [[ -n $changes ]]; then status=inspect; else status=clean; fi
        fi
    fi
    printf '%s\t%s\t%q\n' "$merged" "$status" "$path"
done
