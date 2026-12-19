# io

**A coding agent in 3.76 MB. Nine functions rewritten. All 308 upstream checks passing.**

[What changed](core/src/lib.rt) · [Run it locally](#run-locally) · [Raw benchmarks](perf/) · [Review notes](REVIEW.md)

## oi → io

**No consistent whole-agent speedup across 1,800 launches.** Two functions took less time in both compiler profiles. In speed builds, shell command matching took **15.0% less time** and calculating how much context to keep took **8.4% less**.

### Local agent tasks

| Fresh process · median ms | oi | io | Zig control |
|:---|---:|---:|---:|
| Print version | 2.31 | 2.30 | 2.32 |
| Read one file | 30.08 | 29.41 | 31.08 |
| Read and edit | 28.73 | 29.16 | 30.12 |
| Read eight files | 41.56 | 41.44 | 41.07 |
| Eight reads with 1,000 rules configured | 41.10 | 42.86 | 42.80 |

Each median covers 120 launches with a fresh database and scripted model replies. These binaries use size optimization. The single-read advantage disappeared on the second CPU core. The control keeps the original Zig functions and uses io’s CLI changes. [Method and raw runs](perf/README.md) · [Earlier pilot](RESULTS.md)

### Inside the nine rewritten functions

io had lower median times on **4 of 9** functions in speed builds and **5 of 9** in size builds. The table shows nanoseconds per call. Negative changes favor io.

| Function | Speed · oi | Speed · io | Change | Size · oi | Size · io | Change |
|:---|---:|---:|---:|---:|---:|---:|
| Shell command matching | 26.40 | 22.45 | -15.0% | 142.36 | 36.94 | -74.1% |
| Shell substitution detection | 40.21 | 57.71 | +43.5% | 116.46 | 70.77 | -39.2% |
| Redirect detection | 32.29 | 42.91 | +32.9% | 69.02 | 49.44 | -28.4% |
| Tool name validation | 16.98 | 25.89 | +52.4% | 24.46 | 25.46 | +4.1% |
| Wildcard matching | 14.19 | 14.10 | -0.7% | 14.97 | 16.83 | +12.4% |
| Token estimate | 1.84 | 1.89 | +2.5% | 2.12 | 2.57 | +21.6% |
| Context fit | 2.61 | 2.21 | -15.2% | 3.00 | 3.86 | +28.6% |
| Context limit | 3.59 | 4.91 | +36.6% | 15.04 | 4.49 | -70.1% |
| Retained context budget | 2.58 | 2.36 | -8.4% | 26.37 | 3.26 | -87.6% |

Speed compares Zig `-O fast` with rustc `opt-level=3` over 60 batches. Size compares Zig `ReleaseSmall` with rustc `opt-level=s` over 120 batches. Each batch averages 262,144 indirect calls, which prevent inlining. The results include compiler and call overhead. The 87.6% reduction for retained context in size builds shrank to 8.4% in speed builds.

The shared source uses Rattle’s Rust dialect. Both profiles use rustc to compile it. These measurements do not establish Rattle compiler performance.

## Inside the fork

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
