#!/bin/bash
set -eu
"${ZIG:-zig}" build-lib -dynamic -fllvm -O fast build/ref.zig -femit-bin=build/fast.so
rustc --crate-type=cdylib -C panic=abort -C opt-level=3 build/bridge.rs -o build/iofast.so
sed 's@build/ref.so@build/fast.so@;s@build/io.so@build/iofast.so@' perf/kernel.c > build/fast.c
gcc -O3 build/fast.c -ldl -o build/fast
taskset -c 1 build/fast >perf/fast.jsonl
