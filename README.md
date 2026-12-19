# io

A Linux experiment built from [egoist/oi](https://github.com/egoist/oi/tree/dafb92aeaba0a3b02c55f5a70665b9835ef0c14c), MIT. Credit for the coding agent goes to egoist. The upstream instructions in UPSTREAM.md install oi.

Nine functions move to [Rattle's Rust dialect](core/src/lib.rt). These validate tool names, match wildcard and command rules, detect shell substitutions and redirects, estimate tokens, and decide context limits, fit and retention. The rest of the agent still runs in Zig with its upstream dependencies. io keeps oi's environment variables, configuration, session database and some UI text. Use isolated test data. Keep the executable named `io` because the sandbox helper depends on executable-name recognition. Self-update and the upstream release workflow are disabled.

## Run locally

Use Linux x86-64, Zig 0.17.1, rustc, make, Git and Python 3. Use a fresh checkout. Build for the host only.

```sh
make
./zig-out/bin/io --version
bash check.sh zig-out/bin/io
```

The Makefile removes the dialect marker and contract lines before compiling shared bodies with rustc. A small Rust bridge lends Zig byte slices to the core for the duration of a call. The native build has no formal assurance. Treat this as a test binary.

## Reproduce the comparison

Run from the root of this checkout. The baseline location is relative to that directory.

```sh
mkdir -p ../look
git worktree add --detach ../look/oi dafb92aeaba0a3b02c55f5a70665b9835ef0c14c
(cd ../look/oi && zig build -Doptimize=small)
make
bash control.sh
python3 compare.py
bash check.sh ../look/oi/zig-out/bin/oi
bash check.sh zig-out/bin/io
python3 bench.py
```

compare.py compiles original function bodies with minimal stand-ins for context fields and output limit. It compares nine pairs on fixed-seed inputs. bench.py randomizes execution order in pairs and uses a scripted local model. Raw timings go under build/. See [results](RESULTS.md).

## Rattle verification target

Use [Anthropic's bootstrap guide](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/README.md) with the checkout at ../look/rattle. From core run `bazel build //:iocore`. The bound on retained context is a proposed contract. The Rattle compiler and proof checker have not been run. Even a successful core proof would exclude the bridge and host.
