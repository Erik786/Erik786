# Catch a bad AI release before expanding traffic

A new model passes every global check. French requests account for just 10% of traffic, yet their p95 latency triples and the share of acceptable answers drops by 18 percentage points. This read-only CLI checks each expected cohort and the aggregate before recommending a deployment decision.

## Reproduce the incident

Run from this directory with Python 3.10+ and its standard library.

```sh
python3 -m unittest -v
python3 canary.py --demo | python3 canary.py --csv -
echo "$?"  # 3 is the expected rollback recommendation
```

Measured on the deterministic fixture of 2,000 synthetic requests. Each cell compares baseline → canary.

| Scope | Requests per variant | p95 latency (ms) | Failure rate | Quality pass rate | Decision |
|---|---:|---:|---:|---:|---|
| All | 1,000 | 400 → 400 | 1% → 1.9% | 98% → 96.2% | PROMOTE |
| EN | 900 | 400 → 400 | 1% → 1% | 98% → 98% | PROMOTE |
| FR | 100 | 400 → 1,200 | 1% → 10% | 98% → 80% | ROLLBACK |

**Final result is ROLLBACK.** Ten slow requests out of 1,000 leave the global p95 unchanged. The same ten requests represent one in ten French requests.

## Use local telemetry

```sh
python3 canary.py --csv events.csv --cohorts EN,FR
```

Supply one row per request in a comparable evaluation window. Use anonymous, globally unique request IDs. Both variants must use the same quality rubric, such as a reviewer confirming the correct invoice total in a structured extraction.

```csv
request_id,variant,cohort,latency_ms,failed,quality_pass
b-001,baseline,FR,420,0,1
c-002,canary,FR,980,0,0
c-003,canary,EN,1500,1,0
```

Failed requests count toward latency and must have `quality_pass=0`. A successful response may still fail the business check. This three-row example alone returns HOLD.

## Decision policy

- **HOLD (2)** takes precedence if telemetry is invalid, an expected cohort has fewer than 100 requests in either variant, or any baseline violates an absolute service objective. Pause and investigate before changing traffic.
- **ROLLBACK (3)** if any canary scope exceeds 800 ms nearest-rank p95, exceeds 2% failed requests, or falls below 95% quality. Also triggered by p95 increasing over 20%, failures rising over one percentage point, or quality falling over three points versus the corresponding baseline.
- **PROMOTE (0)** only when every scope passes. The CLI writes JSON to stdout and never changes traffic or contacts a cloud service.

These thresholds illustrate a release policy. Calibrate them against traffic and business risk. The gate assumes comparable cohorts, complete labels and a fixed window. It does not estimate statistical significance, detect missing individual events or correct sampling bias. Exact percentiles require holding the window in memory.

## Debug a boundary case

[Replay a false rollback at exactly 20%](BOUNDARY.md) against the original implementation, then run the same regression test against the fix.
