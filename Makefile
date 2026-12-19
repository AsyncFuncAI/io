ZIG ?= zig
.PHONY: all tests
all: build/libio.a
	$(ZIG) build -Doptimize=small -j3
tests: build/libio.a
	$(ZIG) build test -Doptimize=small -j2
build/libio.a: core/src/lib.rt core/bridge.rs
	mkdir -p build
	sed '/^#!\[dialect(Rust)\]/d; /^    ensures /d' $< > build/policy.rs
	cp core/bridge.rs build/
	rustc --edition 2021 -C opt-level=s -C panic=abort --crate-type staticlib build/bridge.rs -o $@
