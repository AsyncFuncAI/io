# Review notes

Claude Opus 5.5 reviewed the initial diff and harness before the final build. It flagged removing the updater as a confounder, a duplicated retention constant, incomplete input coverage, host-only linking, Rust standard library dependencies and misleading help.

* control.sh builds upstream with io’s main.zig so both have identical update behavior. bench.py lists stock, port, then this control. Use Zig 0.17.1 and the small optimization setting for each.
* compare.py now rebuilds the bridge, extracts keep_tokens from the baseline, models a u32 context window, and samples additional whitespace. trimSpace in this revision trims only space, tab, CR and LF.
* The host bridge now uses no_std and aborts on panic. Only a native Linux x86-64 build is targeted. The update command explains its disabled status. The help shows the shared oi database path.
* Open limits include extreme integer behavior, arbitrary file paths, and shell semantics beyond the original heuristic. The port uses saturating addition for fit and avoids adding three before token division. The sampled numbers are nonnegative and below ten million. Matching oi on these examples cannot establish permission safety.
* The proposed Rattle contract remains unchecked. The review covered an earlier revision and is not an approval of the final code.

## Integration follow-up

Initially the harness placed HOME under TMPDIR, a directory granted write access. Both builds failed two confinement checks. After separating the directories, upstream passed all 308 checks. The first io build still failed shell and MCP confinement. In ten isolated shell checks the file was created ten times by io and zero times by stock oi. Swapping executable names swapped the behavior. Kernel.isOiBinary now recognizes the exact io name so the agent can invoke its own sandbox helper. The upstream test suite already exercises both paths. Preserve the executable name.
