# io versus oi

The partial port matched all 180,000 sampled results. There is no convincing speed advantage. This measures Zig with rustc-compiled shared bodies. Rattle code generation and proof checking remain untested.

| Linux x86-64, Zig 0.17.1 small | oi | io | Zig control |
|---|---:|---:|---:|
| Binary bytes | 3,776,520 | 3,762,096 | 3,766,376 |
| Version median / p95 ms | 4.237 / 5.201 | 4.106 / 5.563 | 4.185 / 5.800 |
| Scripted read median / p95 ms | 21.690 / 26.522 | 21.089 / 27.989 | 21.183 / 29.179 |

The median read difference against the control was 0.094 ms. The control uses the changed CLI with the original Zig core. It retains its oi name and original kernel name check. Removing update paths accounts for much of the size change. Compared with stock oi, io had a slightly slower p95 even though the median was lower.

Each command ran in randomized order for two warmup rounds and 31 measured rounds. Wall time includes process launch. The scripted turn asks a mock provider for a tool call, reads a local fixture and receives a fixed final answer. It measures neither model quality nor live network latency. Raw arrays in results are in table order, in milliseconds. One machine, one run. See REVIEW.md for the initial confinement failures.

The differential comparison used 20,000 seeded cases per function across tool validity, wildcard matching, command matching, substitution, redirection, tokens, retention, limit and fit. Inputs are synthetic, and matching the original does not establish correctness.

Both stock oi and the corrected io passed 308 of 308 upstream end-to-end checks with separate temporary home and scratch directories, including shell and MCP confinement.
