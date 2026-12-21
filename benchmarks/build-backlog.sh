#!/usr/bin/env bash
set -euo pipefail

out="$RUNNER_TEMP/benchmark-output"
bin="$RUNNER_TEMP/benchmark-bin"
stock_fang="$RUNNER_TEMP/backlog-stock"
candidate_fang="$RUNNER_TEMP/backlog-fang"
stock_rattle=$(dirname "$RATTLE_WORKSPACE")
candidate_rattle="$RUNNER_TEMP/backlog-rattle"
candidate_module="$candidate_rattle/rattle"
upstream_patch="$GITHUB_WORKSPACE/benchmarks/rattle-listen-backlog-candidate.patch"
fang_patch="$GITHUB_WORKSPACE/benchmarks/fang-listen-backlog-fixture.patch"
revision=$(git rev-parse HEAD)
rattle_revision=3237c1496bb7566637d2bacf51c67d8c984d4e56
compiler_sha=f33002fbf311d44a0c1d4df229dbcbed5bdb06e401a992fb12f615fdc35747e0
tcp_source=rattle/library/third_party/rust/std/src/net/tcp.rt
tcp_test_source=rattle/tests/programs/linux/tcp/src/main.rt
bazel_pin=$(cat .bazelversion)
provenance="$out/backlog-provenance.log"

check_bazel() {
    test "$(cat .bazelversion)" = "$bazel_pin"
    test "$(bazel --version)" = "bazel $bazel_pin"
}

check_compiler() {
    printf '%s  %s\n' "$compiler_sha" "$1/build/rattle" | sha256sum --check
}

build_fixture() (
    cd "$1/benchmarks"
    check_bazel
    bazel --batch build --override_module="rattle=$2" \
        --sandbox_default_allow_network=false //:fang_server
    install -m 755 bazel-bin/fang_server "$bin/$3"
    printf '%s target=//:fang_server o3=True proofs=default build=passed\n' "$3" >> "$provenance"
    sha256sum "$bin/$3" >> "$provenance"
)

{
    set -x
    test -n "$WORKFLOW_REVISION"
    test "$revision" = "$GITHUB_SHA"
    test "$RATTLE_COMMIT" = "$rattle_revision"
    test "$(git -C "$stock_rattle" rev-parse HEAD)" = "$rattle_revision"
    git -C "$stock_rattle" diff --exit-code HEAD
    # Pin the bytes of the retained PR diff, not a mutable PR URL.
    test "$(git hash-object "$upstream_patch")" = b7b4843456873ae45575340a2be46b3b03d1d928
    check_compiler "$RATTLE_WORKSPACE"
    check_bazel
    printf 'fang_commit=%s workflow_sha=%s rattle_commit=%s rattle_pr_head=%s bazel=%s\n' \
        "$revision" "$WORKFLOW_REVISION" "$rattle_revision" 262290d69281dec880152565dd36344197a6bf46 "$bazel_pin" \
        > "$provenance"
    sha256sum "$upstream_patch" "$fang_patch" "$RATTLE_WORKSPACE/build/rattle" \
        .github/workflows/benchmarks.yml benchmarks/{build-backlog.sh,BUILD.bazel,MODULE.bazel,run.py,test_run.py} \
        benchmarks/client/{main.go,main_test.go} "$stock_rattle/$tcp_source" "$stock_rattle/$tcp_test_source" >> "$provenance"
    cp "$upstream_patch" "$fang_patch" "$out/"

    git worktree add --detach "$stock_fang" "$revision"
    git worktree add --detach "$candidate_fang" "$revision"
    git -C "$stock_rattle" worktree add --detach "$candidate_rattle" "$rattle_revision"
    test -z "$(git -C "$stock_fang" status --porcelain)"
    test -z "$(git -C "$candidate_fang" status --porcelain)"
    test -z "$(git -C "$candidate_rattle" status --porcelain)"
    git -C "$candidate_rattle" apply --index "$upstream_patch"
    test "$(git -C "$candidate_rattle" diff --cached --name-only)" = "$(printf '%s\n' "$tcp_source" "$tcp_test_source")"
    git -C "$candidate_fang" apply --index "$fang_patch"
    test "$(git -C "$candidate_fang" diff --cached --name-only)" = src/server.rt
    install -D -m 755 "$RATTLE_WORKSPACE/build/rattle" "$candidate_module/build/rattle"
    check_compiler "$candidate_module"
    sha256sum "$candidate_module/build/rattle" "$stock_fang/src/server.rt" "$candidate_fang/src/server.rt" \
        "$candidate_rattle/$tcp_source" "$candidate_rattle/$tcp_test_source" >> "$provenance"
    set +x
} > "$out/backlog-prepare.log" 2>&1

build_fixture "$stock_fang" "$RATTLE_WORKSPACE" stock > "$out/backlog-stock-build.log" 2>&1
(
    cd "$candidate_module"
    check_bazel
    # The pinned workspace names this tcp_test. It checks connect/accept, not queue behavior.
    bazel --batch test --sandbox_default_allow_network=false --nocache_test_results --test_output=all \
        //tests/programs/linux/tcp:tcp_test
) > "$out/backlog-rattle-tcp-check.log" 2>&1
build_fixture "$candidate_fang" "$candidate_module" backlog > "$out/backlog-candidate-build.log" 2>&1
(
    cd "$candidate_fang"
    check_bazel
    bazel --batch test --override_module="rattle=$candidate_module" --sandbox_default_allow_network=false \
        --nocache_test_results --test_output=all //:protocol_test //tests:exchange_loopback_test
) > "$out/backlog-fang-checks.log" 2>&1
(
    cd "$candidate_fang/tests/consumer"
    check_bazel
    bazel --batch test --override_module="rattle=$candidate_module" --sandbox_default_allow_network=false \
        --nocache_test_results --test_output=all //:standalone_server_test //:app_loopback_test
) > "$out/backlog-consumer-checks.log" 2>&1
{
    check_compiler "$RATTLE_WORKSPACE"
    check_compiler "$candidate_module"
    git -C "$stock_rattle" diff --exit-code HEAD
    git -C "$stock_fang" diff --exit-code HEAD
    git -C "$candidate_rattle" diff --exit-code
    git -C "$candidate_fang" diff --exit-code
} >> "$out/backlog-prepare.log" 2>&1
