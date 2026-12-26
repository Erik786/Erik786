# A rollback at exactly 20%

A release check rejected an increase in p95 latency from **100.10 ms to 120.12 ms**. The rollout policy permits increases of up to and including 20%. Both values sit well below the 800 ms ceiling.

This is a debugging exercise from this repository. The failure and fix are public. The input is synthetic.

## Task

Start from [the original decision function](https://github.com/Erik786/Erik786/blob/584f7a720046f1ff8da675647d95183ddcaa235d/canary/canary.py). Explain the false rejection, write a failing test, and correct the comparison without relaxing the policy. Keep the CSV format, JSON output, exit codes, cohort checks and minimum sample size unchanged.

With a healthy baseline, zero failed requests and 100% quality, the expected decisions are as follows.

| Baseline p95 | Candidate p95 | Decision |
|---:|---:|:---|
| 100.10 ms | 120.11 ms | PROMOTE |
| 100.10 ms | 120.12 ms | PROMOTE |
| 100.10 ms | 120.13 ms | ROLLBACK |

An unhealthy baseline must still put the deployment on hold. Do not round the latency measurements to whole milliseconds.

## Replay the failing test

Run this from the root of a full clone. This copies the historical module into a temporary directory, leaving your checkout untouched. The first run should fail on the middle row only.

```sh
(
  set -e
  case_dir=$(mktemp -d)
  trap 'rm -f "$case_dir/canary.py" "$case_dir/test_canary.py" && rmdir "$case_dir"' EXIT
  git show 584f7a720046f1ff8da675647d95183ddcaa235d:canary/canary.py > "$case_dir/canary.py"
  cp canary/test_canary.py "$case_dir/"
  cd "$case_dir"
  python3 -B -m unittest -v -k fractional
)
```

Run the same test against the current implementation, then check all four examples.

```sh
(cd canary && python3 -B -m unittest -v -k fractional)
python3 -B verify.py
```

## Diagnosis and fix

In binary floating-point arithmetic, `100.1 * 1.2` evaluates to `120.11999999999999`. The candidate appears to exceed the limit. The [patch and regression test](https://github.com/Erik786/Erik786/commit/69094857f5d676f9d0406f853a6322723596b2d7) compare decimal representations for the ratio check and preserve the strict greater-than operator. Adding an arbitrary tolerance would change which values are acceptable.

The input parser still reads floats. If the contract requires more precision than a float can represent, parse decimal strings at ingestion and define an explicit serialization policy.
