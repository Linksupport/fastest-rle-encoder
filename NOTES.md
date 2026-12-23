# Run-Length Encoder — Method Notes

## Goal
Read one line (1..900k lowercase a-z) from `/input/<id>.in` (or stdin if
`/input` missing/empty), write RLE (`letter` + decimal run length, no
separators) to `/output/<id>.out` (or stdout). Python 3.13 stdlib only,
no network. Least CPU time over repeated runs wins; worst-case shapes
matter (3 hidden tests at exactly 900k).

## Methods compared (all on bytes, 900k inputs, Python 3.13, best-of-11)

Timings in seconds (this VM; absolute numbers differ from grader, use
rankings not absolutes):

| shape     | loop | groupby | interleave | hybrid |
|-----------|------|---------|------------|--------|
| all_same  | .052 | .011    | .058       | .011   |
| alt2      | .178 | .252    | .029       | .029   |
| cycle26   | .178 | .279    | .029       | .029   |
| random    | .175 | .246    | .053       | .053   |
| run2      | .115 | .128    | .177       | .116   |
| run3      | .127 | .116    | .137       | .095   |
| run5      | .110 | .057    | .079       | .058   |
| run50     | .055 | .018    | .024       | .018   |
| mixed     | .057 | .022    | .031       | .022   |

- `loop`: per-run byte loop, length via precomputed str table. Worst
  case ~0.18s on many length-1 runs (alt2/cycle26/random).
- `groupby`: `len(list(g))` over itertools.groupby. Best for few long
  runs (all_same 0.011s) but catastrophic on many short runs (0.25s).
- `interleave`: bytearray slice-assign letters at even slots, `b'1'` at
  odd slots (C speed), then fix only runs of length >=2 via
  `re.finditer(rb'(.)\1+')`. Wins big on length-1-heavy shapes (alt2
  0.029s) but loses on runs of length ~2-5 (run2 0.177s: 450k fixes).

## Conclusion: no single method wins; use a hybrid dispatch
Sample the first 2048 bytes, count runs, compute run density
`runs/sample_len`. Dispatch:
- density > 0.5  -> interleave (mostly length-1 runs)
- density < 0.35 -> groupby (few long runs)
- otherwise      -> loop (short runs, e.g. run2/run3)

Worst case for the hybrid is run2 at ~0.116s vs 0.178s for the best
single method's worst case. Roughly 1.5x improvement on the worst shape.

(First-round notes; timings/verification to be confirmed below.)

## Final round

Change: removed the second compiled regex `_RER` (`rb'(.)\1*'`), which was
used only to count runs in the first 2048-byte sample. Run count is now
computed directly as `1 + sum(a != b for a, b in zip(s, s[1:]))`, which is
exactly the number of runs in the sample and produces the same density and
therefore the same dispatch for every input. Verified:

    pass: 611 correct / 0 fail
    shape all_same   time 0.0522s (incl. startup)
    shape alt2       time 0.0716s (incl. startup)
    shape cycle26    time 0.0725s (incl. startup)
    shape random     time 0.0968s (incl. startup)
    shape run2       time 0.1555s (incl. startup)
    shape run5       time 0.0964s (incl. startup)
    shape run50      time 0.0544s (incl. startup)
    shape mixed      time 0.0585s (incl. startup)
    total pass: 619
