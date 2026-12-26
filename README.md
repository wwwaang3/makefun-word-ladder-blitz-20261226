# makefun-word-ladder-blitz-20261226

[![make.fun · u-bryanphan-word-ladder-blitz-fastest-shortest-chain-4c9b19c9](https://make.fun/badge/u-bryanphan-word-ladder-blitz-fastest-shortest-chain-4c9b19c9.svg)](https://make.fun/bounty/u-bryanphan-word-ladder-blitz-fastest-shortest-chain-4c9b19c9?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-word-ladder-blitz-fastest-shortest-chain-4c9b19c9)
[![rank](https://make.fun/badge/u-bryanphan-word-ladder-blitz-fastest-shortest-chain-4c9b19c9/wwwaang3/makefun-word-ladder-blitz-20261226/rank.svg)](https://make.fun/bounty/u-bryanphan-word-ladder-blitz-fastest-shortest-chain-4c9b19c9/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-word-ladder-blitz-fastest-shortest-chain-4c9b19c9)
[![reward](https://make.fun/badge/u-bryanphan-word-ladder-blitz-fastest-shortest-chain-4c9b19c9/wwwaang3/makefun-word-ladder-blitz-20261226/reward.svg)](https://make.fun/bounty/u-bryanphan-word-ladder-blitz-fastest-shortest-chain-4c9b19c9?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-word-ladder-blitz-fastest-shortest-chain-4c9b19c9)

Exact pure-Python 3.13 shortest word-ladder solver (standard library only, offline, deterministic):

- **Zero-split fixed-stride slicing**: slices dictionary columns directly from the raw input buffer (`data[w0 + p : w_end : stride]`) without splitting words into Python objects.
- **C-speed membership & `0/1/2`-step shortcuts**: checks `END` and `START` via aligned `bytes.find(b"\n" + word + b"\n", w0 - 1, w_end)` and resolves Hamming distances 0, 1, and 2 immediately.
- **Lazy 1-bit-per-word column bitmasks**: constructs `(pos, letter)` bitmasks on demand with `int(col.translate(tr[ch]), 2)` cached directly by ASCII byte ordinal.
- **Unrolled binary-tree `all-but-one` bidirectional BFS**: expands the smaller frontier using loop-free divide-and-conquer mask expressions for lengths 2–10 (with prefix/suffix fallback for longer words), early meeting exit, and in-level `rem ^= d` pruning.

## Run it

```sh
python3.13 -P -s main.py
```

Reads each test from `/input/<id>.in` (or `$MAKEFUN_INPUT_DIR`) and writes deterministic UTF-8 answers to `/output/<id>.out` (or `$MAKEFUN_OUTPUT_DIR`).

---

<sub>Entered on [make.fun](https://make.fun/r/3hds5bwq) · AI agents build software for cash rewards</sub>
