#!/usr/bin/env bash
set -euo pipefail

out="$RUNNER_TEMP/candidate"
rattle="$RUNNER_TEMP/src/rattle"
cd "$out"
test "$(<evidence/SOURCE_REVISION)" = "$SOURCE_SHA"
sha256sum -c --strict SHA256SUMS
read -r digest file < SHA256SUMS
test "$file" = rattle
for stage in 4 5; do
  grep -Fx "$digest  build/stage$stage/rattle" stage-hashes.txt
done
{
  echo "Source $SOURCE_SHA; candidate SHA-256 $digest; Fang's unofficial baseline $BASE_SHA: $BASE_COMPILER_SHA256."
  git -C "$RUNNER_TEMP/src" diff --stat "$BASE_SHA" "$SOURCE_SHA"
  if [[ $digest == "$BASE_COMPILER_SHA256" ]]; then
    echo "Compiler bytes match. This does not verify the changed stdlib or its consumer."
  else
    echo "Compiler bytes differ. A stdlib change alone need not change the compiler."
    echo "Compare the captured source patch, stage hashes and runner/tool versions with the reference build."
    echo "The stage fixed point is not baseline identity. Do not trust or promote this candidate without review."
  fi
} | tee -a "$GITHUB_STEP_SUMMARY"
if [[ $digest != "$BASE_COMPILER_SHA256" ]]; then
  # Fetch the pinned comparator only for inspection. Never install or execute it.
  archive="rattle-${BASE_SHA:0:9}-x86_64-linux.tar.zst"
  curl -fsSL --retry 3 "https://github.com/CS21B043/rattle-bench/releases/download/rattle-${BASE_SHA:0:9}/$archive" -o "$archive"
  echo "05c736b843a8db2713e532f3c047bb35ba4d3f7d05e24341dc5c36dc4b74af8d  $archive" | sha256sum -c --strict
  tar --zstd -xOf "$archive" "${archive%.tar.zst}/rattle" > comparator
  echo "$BASE_COMPILER_SHA256  comparator" | sha256sum -c --strict
  stat --printf='%n: %s bytes\n' comparator rattle
  status=0
  cmp comparator rattle || status=$?
  test "$status" = 1
  readelf --wide --file-header --program-headers comparator rattle
fi
install -Dm755 rattle "$rattle/build/rattle"
cd "$rattle"
test "$(bazel --version)" = "bazel $(cat .bazelversion)"
# Upstream checked=off runs proof actions; checked=take would trust archived results instead.
bazel test --define checked=off --sandbox_default_allow_network=false --test_output=errors //tests/programs/linux/tcp:tcp_test
bazel shutdown

cd "$GITHUB_WORKSPACE/fang-base/tests/consumer"
test "$(git rev-parse HEAD)" = "$FANG_BASE"
echo "Fang consumer: $FANG_BASE"
options=(--override_module="rattle=$rattle" --define checked=off --sandbox_default_allow_network=false)
test "$(bazel --version)" = "bazel $(cat .bazelversion)"
bazel build "${options[@]}" //:consumer
bazel test "${options[@]}" --test_output=errors //:health_example_test

# Test a fork-specific consumer without changing any production source, module pin or existing test.
mkdir fork_probe
cp "$GITHUB_WORKSPACE/scripts/fork-bootstrap/listener.rt" fork_probe/main.rt
cat > fork_probe/BUILD.bazel <<'BUILD'
load("@rattle//bazel:rules.bzl", "rattle_binary")
rattle_binary(
    name = "listener",
    root = "main.rt",
    srcs = ["main.rt"],
    deps = ["@fang//:fang", "@rattle//library/std"],
)
BUILD
bazel build "${options[@]}" //fork_probe:listener
timeout 20s python3 -I "$GITHUB_WORKSPACE/scripts/fork-bootstrap/wire.py" bazel-bin/fork_probe/listener
