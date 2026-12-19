#!/bin/bash
set -eu
if ! test -d ../look/control; then
    git worktree add --detach ../look/control dafb92aeaba0a3b02c55f5a70665b9835ef0c14c
fi
test "$(git -C ../look/control rev-parse HEAD)" = dafb92aeaba0a3b02c55f5a70665b9835ef0c14c
cp src/main.zig ../look/control/src/main.zig
(cd ../look/control && "${ZIG:-zig}" build -Doptimize=small -j2)
