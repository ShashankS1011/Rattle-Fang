#!/usr/bin/env bash
set -euo pipefail

cd "$RUNNER_TEMP"
exec > >(tee "evidence/$GITHUB_JOB-build.log") 2>&1
export CARGO_HOME="$RUNNER_TEMP/cargo-home"
mkdir -p cargo-home
if [[ $GITHUB_JOB != slice1 ]]; then
  # Archive paths and Cargo's offline registry must resolve exactly as on the preceding VM.
  printf '%s  incoming/checkpoint.tar.zst\n' "$PREVIOUS_SUM" | sha256sum -c --strict
  tar --zstd -xf incoming/checkpoint.tar.zst
  test "$(<evidence/checkpoint-root)" = "$RUNNER_TEMP"
  test "$(<evidence/checkpoint-source)" = "$SOURCE_SHA"
  rm incoming/checkpoint.tar.zst
fi

sudo apt-get update -qq
sudo apt-get install -y --no-install-recommends musl=1.2.4-2 musl-dev=1.2.4-2 musl-tools=1.2.4-2
dpkg-query -W gcc musl musl-dev musl-tools zstd
(cd src/antt && rustup target add x86_64-unknown-linux-musl && rustc -vV && cargo -V)

# Only the reviewed stage driver is used; its steps.sh comes from the exact candidate checkout.
curl -fsSL --retry 3 "https://raw.githubusercontent.com/CS21B043/rattle-bench/$BENCH_SHA/scripts/bootstrap-resumable.sh" -o driver
test "$(git hash-object driver)" = 246cd5f8a3b20de7c5fbd6e45ccfc27c69c4505a
sha256sum driver
status=0
timeout --verbose --kill-after=2m 305m bash driver "$RUNNER_TEMP/src/rattle" \
  2> >(tee "evidence/$GITHUB_JOB-stderr.log" >&2) || status=$?
cd src/rattle
for file in build/cargo/release/antt build/stage1/bootstrap build/stage{2..5}/rattle; do
  if [[ -f $file ]]; then sha256sum "$file"; fi
done
git diff --exit-code HEAD
cd "$RUNNER_TEMP"
if (( status != 0 )); then
  if [[ $status != 124 && $status != 137 ]] ||
     ! grep -Fq 'timeout: sending signal TERM' "evidence/$GITHUB_JOB-stderr.log"; then
    exit "$status"
  fi
  if [[ $GITHUB_JOB == slice6 ]]; then
    echo "::error::Six bootstrap slices exhausted without a completed stage 4/5 comparison."
    exit 1
  fi
  printf '%s\n' "$RUNNER_TEMP" > evidence/checkpoint-root
  printf '%s\n' "$SOURCE_SHA" > evidence/checkpoint-source
  # Include only generated build state, the isolated Cargo home and completed evidence.
  # Logs from this process are still open: snapshot them before invoking tar.
  mkdir evidence-snapshot
  cp -a evidence/. evidence-snapshot/
  tar -I 'zstd -3 -T0' --transform='s,^evidence-snapshot,evidence,' \
    -cf checkpoint.tar.zst src/rattle/build cargo-home evidence-snapshot
  sum=$(sha256sum checkpoint.tar.zst)
  printf 'Checkpoint: %s\n' "$sum"
  echo "checksum=${sum%% *}" >> "$GITHUB_OUTPUT"
  exit 0
fi

cd src/rattle
diff --recursive --brief build/stage4 build/stage5
cmp build/stage5/rattle build/rattle
mkdir "$RUNNER_TEMP/candidate"
out="$RUNNER_TEMP/candidate"
find build/stage{4,5} -type f -print0 | sort -z | xargs -0 sha256sum > "$out/stage-hashes.txt"
install -m 755 build/rattle "$out/rattle"
cp ../{LICENSE,NOTICE} "$out"
cd "$out"
sha256sum rattle > SHA256SUMS
# At this revision --version returns usage, not a version number. Preserve the actual response.
status=0
./rattle --version > version.txt 2>&1 || status=$?
echo "exit=$status" >> version.txt
if (( status != 0 )); then grep -Fq 'usage: rattle STEP' version.txt; fi
./rattle --help > help.txt
cp -a "$RUNNER_TEMP/evidence" .
echo "complete=true" >> "$GITHUB_OUTPUT"
