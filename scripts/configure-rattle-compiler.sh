#!/usr/bin/env bash
set -euo pipefail

# Supply the compiler without overriding the Rattle source module.
compiler=$1
repo=$(mktemp -d "$RUNNER_TEMP/rattle-compiler.XXXXXX")
install -m 755 "$compiler" "$repo/verified-rattle"
touch "$repo/REPO.bazel"
cat > "$repo/BUILD.bazel" <<'EOF'
genrule(
    name = "rattle",
    srcs = ["verified-rattle"],
    outs = ["rattle-bin"],
    cmd = "cp $< $@",
    executable = True,
    visibility = ["//visibility:public"],
)
EOF
printf 'build --inject_repository=fang_rattle_compiler=%s --@rattle//bazel:rattle=@fang_rattle_compiler//:rattle\n' \
    "$repo" >> "$HOME/.bazelrc"
