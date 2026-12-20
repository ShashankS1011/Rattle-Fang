#!/usr/bin/env bash
set -euo pipefail

# Archive a commit, not a tree: Git uses the commit time for tar entries.
commit=$(git rev-parse --verify "${1:?expected commit}^{commit}")
destination=${2:?expected new output directory}
mkdir -- "$destination"
archive=fang-v0.1.0.tar.gz
git -c tar.umask=002 archive --format=tar --prefix=fang-v0.1.0/ "$commit" |
  gzip -n -6 > "$destination/$archive"
(cd "$destination" && sha256sum "$archive" > SHA256SUMS)
