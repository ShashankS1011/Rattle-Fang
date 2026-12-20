#!/usr/bin/env bash
set -euo pipefail

cd "$RUNNER_TEMP"
mkdir -p evidence
exec > >(tee "evidence/$GITHUB_JOB-environment.txt") 2>&1
uname -a
lscpu
free -h
df -h . /mnt
printf 'runner image=%s/%s; workflow=%s; run=%s/%s\n' \
  "$ImageOS" "$ImageVersion" "$GITHUB_SHA" "$GITHUB_RUN_ID" "$GITHUB_RUN_ATTEMPT"
test "$RUNNER_OS/$RUNNER_ARCH" = Linux/X64
grep -qw avx2 /proc/cpuinfo
test "$(nproc)" -ge 4
awk '/^MemTotal:/ {exit !($2 >= 14 * 1024 * 1024)}' /proc/meminfo

# Fail explicitly on an undersized image; never reclaim unrelated files or disable existing swap.
gib=$((1024 ** 3))
available() { df -B1 --output=avail "$1" | tail -1; }
test "$(available /mnt)" -ge "$((25 * gib))"
swap=/mnt/fang-bootstrap.swap
sudo install -m 600 /dev/null "$swap"
sudo fallocate -l 24G "$swap"
sudo mkswap "$swap"
sudo swapon "$swap"
swapon --show --bytes
test "$(swapon --noheadings --bytes --show=NAME,SIZE | awk -v file="$swap" '$1 == file {print $2}')" -ge "$((24 * gib - 4096))"
test "$(available .)" -ge "$((30 * gib))"

git init -q src
git -C src fetch --depth=1 "$SOURCE_URL" "$SOURCE_SHA" "$BASE_SHA"
git -C src checkout --detach "$SOURCE_SHA"
test "$(git -C src rev-parse HEAD)" = "$SOURCE_SHA"
git -C src rev-parse 'HEAD^{tree}'
git -C src diff --stat "$BASE_SHA" "$SOURCE_SHA"
git -C src diff "$BASE_SHA" "$SOURCE_SHA" > evidence/source.patch
printf '%s\n' "$SOURCE_SHA" > evidence/SOURCE_REVISION
echo "source=$SOURCE_URL baseline=$BASE_SHA"
echo "reference=https://github.com/CS21B043/rattle-bench/actions/runs/50370021049"
echo "reference revision=$BENCH_SHA paths=.github/workflows/{build-rattle,bootstrap-run}.yml scripts/{build-rattle,bootstrap-resumable}.sh"
sha256sum src/rattle/bootstrap{.sh,/steps.sh} src/antt/{Cargo.lock,rust-toolchain.toml}
