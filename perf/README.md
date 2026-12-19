# Reproduce the comparison

Run the root README build steps through control.sh and compare.py first. These tests use CPU IDs 1–3, GCC, taskset and the Python standard library. Run on a quiet machine. Per-run timing varies on a shared host.

```sh
python3 perf/agent.py
REPEAT=1 python3 perf/agent.py
gcc -O3 perf/kernel.c -ldl -o build/kernel
taskset -c 2 build/kernel >perf/kernel.jsonl
taskset -c 1 build/kernel >perf/kernel1.jsonl
bash perf/fast.sh
python3 perf/summary.py
```

All raw rows are [block, workload, execution order, elapsed values]. For functions the order number identifies which library ran first. For processes the permutation uses indices 0 (oi), 1 (io), 2 (Zig control). Elapsed arrays always use that fixed order.

## Native calls

Each C loop calls one exported function through a function pointer 262,144 times, verifies equal aggregate returns and reports ns per call including loop and ABI costs. Two warmups precede 60 measured batches. Order alternates. String tests cycle eight fixed inputs or 64 pattern/input pairs. Numeric tests sweep 0 through 262,143. No production workload weighting. The extracted Zig functions use stand-ins for context fields. The executable can inline Zig functions, so isolated timings cannot predict whole-agent speed.

Primary numbers pool two runs on CPUs 2 and 1, using Zig 0.17.1 ReleaseSmall and rustc 1.97.1 opt-level=s. A separate forced LLVM size build produced byte-identical Zig code on this host. Its extra timing run is in llvm.jsonl and excluded from pooled results. The fast column uses one run with Zig -fllvm -O fast and rustc opt-level=3. This compares implementations and toolchains together. Rattle did not generate these binaries.

## Agent

Two runs on CPUs 2 and 3. Each uses ten blocks of all six execution orders per task after one warmup block, 120 measurements per binary per task in total. The control builds stock Zig with io's CLI changes. The executable name and sandbox recognition differ. Each child has a fresh temporary home, workspace and database. Wall time includes process startup and mock request recording. File contents and final response are checked. The rule fixture configures 1,000 nonmatching MCP deny patterns with eight reads. It measures the entire command including configuration and does not count rule evaluations. No live inference.

Linux x86-64, Intel Xeon Skylake virtual CPU. Some early runs overlapped on this shared machine. Interpret small differences cautiously. For example, single-read medians were 31.64 vs 29.28 ms on CPU 2 and 29.77 vs 29.78 on CPU 3. The root tables use ratios of pooled medians. Run summary.py to regenerate. The optional report.py shows first-run paired ratios and descriptive block bootstrap intervals only.
