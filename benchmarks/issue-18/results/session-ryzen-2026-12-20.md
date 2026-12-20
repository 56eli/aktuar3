# Ryzen session 2026-12-20: every #18 speed merge against its first parent

Raw output: `session-ryzen-2026-12-20.txt` (stdout, `session.tsv`, each pair's `run.log` summary, loadavg, HEAD
`6301a3f`). Machine pc1 (Ryzen 5 2400G). Command `session.R --out=../ry-sess --rounds=7`. It ran in two attempts
(12:21–16:03 and 16:06–17:25 UTC). Attempt 1 stopped because `/tmp` (2 GB tmpfs) was full. The 7 pairs it had
finished were kept, and attempt 2 ran pr32, pr31 and round.
Load gate: no timing stayed above the limit after 3 re-runs, in any pair.

## Which column to judge by: nonGC

R's GC time varies between processes. The code alone does not fix it. Two pairs show this with builds whose `R/`
and `src/` are the same:

| scenario `sicr_full_n1000` | cpu | nonGC | GC |
|---|---|---|---|
| `87a74d8` (pr27 cand) | 19.531 | 14.628 | 4.903 |
| `1d95502` (pr30 base; #29 changed tests only) | 17.505 | 14.587 | 2.918 |
| `f628890` (pr31 cand) | 17.724 | 13.435 | 4.289 |
| `f628890` (round cand) | 17.579 | 13.439 | 4.140 |

With the same code, GC moved by 2 s (68 %) and nonGC by 0.3 %. The cpu losses of −6..−15 % in pr27 and pr30 on
the full scenarios n100–n1000 come with a nonGC change of −0.2..+0.7 %. Those two merges do not touch that path,
so these losses are GC noise. Each merge is judged on nonGC below.

Noise floor in nonGC, from pairs whose code leaves the scenario untouched: pr27 on the full scenarios ranges from −1.5 % to +0.6 % at n ≤ 10,
and stays within ±0.2 % at n ≥ 100.

## Verdict per merge (nonGC gain, + = merge faster)

| pair | item | range n=1..10000 | verdict |
|---|---|---|---|
| pr19 | 3 | +0.8 .. +21.4 | faster; n=1 neutral |
| pr20 | 4 | +3.9 .. +19.7 | faster at every n; 8 non-series results not `identical()` (item 4 is allowed to differ within 1e-4; this run does not report the size of the difference) |
| pr21 | 6 | −3.1 (n=1) .. +24.3 | faster from n=10; **n=1 −3.1 %** (0.0561 → 0.0578 s, 24 reps) is outside the floor; needs a re-run |
| pr22 | 7 | −0.8 .. +4.0 | small; above the floor at n=10000 (+2.5) and noann (+4.0) |
| pr23 | 15 | series +8.7 .. +11.5; non-series −1.4 .. −0.3 | faster on series. The non-series path changes by one `isTRUE()` per call, so −0.4 % at n=10000 (0.6 s) cannot come from it; likely build layout. Unproven either way |
| pr27 | 8 | series +18.0 .. +28.3; full −1.5 .. +0.6 | faster on series; full unchanged |
| pr30 | 11, 12 | +0.2 .. +20.7 (n=1 −0.3) | faster on series and noann; full neutral |
| pr32 | 9 | +0.4 .. +7.4 | faster; n=1 +1.1 |
| pr31 | 14 | −0.8 .. +1.6 | neutral, as expected (progress plumbing) |
| round | all | +0.2 (n=1) .. +62.4 | **42 % at n=1000, 42 % at n=10000, 57–59 % noann, 61–62 % series n100 and n1000; n=1 unchanged** |

Whole round, CPU per call (base `f7b5c16` → `f628890`): `sicr_full_n10000` 241.1 s → 137.4 s,
`sicr_series_full_n1000` 43.7 s → 15.8 s, `sicr_full_n1` 0.141 s → 0.103 s (nonGC 0.0554 → 0.0553 s).

## Open

- pr21 at n=1: re-run `sicr_full_n1` and `sicr_full_n10` with more rounds, next to a same-code control
  (pr27 base/cand, whose full path is identical).
- pr20: the size of the difference allowed within 1e-4 is not measured on Ryzen; this file does not verify it.
