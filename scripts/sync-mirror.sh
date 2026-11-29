#!/usr/bin/env bash
set -euo pipefail

# Never overwrite the source repository. Only this disposable mirror may be aligned.
if [[ "${GITHUB_REPOSITORY:-}" != 'a496263365/a496263365.github.io' ]]; then
  echo 'Refusing to synchronize outside the designated mirror repository.' >&2
  exit 1
fi

upstream_url="${MIRROR_UPSTREAM_URL:-https://github.com/lixutian/lixutian.github.io.git}"
git fetch --no-tags origin refs/heads/master:refs/remotes/origin/master
git fetch --no-tags "$upstream_url" refs/heads/master
expected=$(git rev-parse refs/remotes/origin/master)
target=$(git rev-parse FETCH_HEAD)

if [[ "$expected" != "$target" ]]; then
  # Mirror-only commits are deliberately discarded; abort if another writer raced us.
  git push --force-with-lease="refs/heads/master:$expected" origin "$target:refs/heads/master"
else
  echo 'Mirror already matches upstream.'
fi

if [[ -n "${GITHUB_OUTPUT:-}" ]]; then
  echo "target=$target" >> "$GITHUB_OUTPUT"
fi
