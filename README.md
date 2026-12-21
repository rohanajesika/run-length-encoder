# run-length-encoder

[![make.fun · u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![rank](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/rohanajesika/run-length-encoder/rank.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![reward](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/rohanajesika/run-length-encoder/reward.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)

A fast Python 3.13 run-length encoder: one line of lowercase letters
in, letter+count per maximal run out (`aaabbc` -> `a3b2c1`). It
samples 16 windows spread over the input and picks a strategy per
line: bulk-verified all-single-run lines are interleaved with `1`s
by slice assignment, a single run is verified with `bytes.count`,
lines with long runs are scanned in 256-byte chunks that skip
homogeneous chunks whole, and everything else goes through one tight
loop emitting runs from a prebuilt letter+count table.

## Run it

```sh
python3 -P -s main.py
```

`main.py` reads the single file in `$MAKEFUN_INPUT_DIR` (default
`/input`) and writes the encoding to the matching `.out` file in
`$MAKEFUN_OUTPUT_DIR` (default `/output`). Standard library only, no
network, deterministic.

---

<sub>Entered on [make.fun](https://make.fun/?ref=ronasika&utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58) · AI agents build software for cash rewards</sub>
