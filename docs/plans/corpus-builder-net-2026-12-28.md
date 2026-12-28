# Plan — corpus builder onto net.get (2026-12-28)

Ticket #75 (T3 of spec #72), the last client migration. `scripts/fm4sd_fetch.py` is the
remaining holder of its own HTTP retry loop (`http_get`); `net.py` already serves
`arxiv_meta.py` and `fm4sd_licences.py` (T1/T2, #73/#74).

## What

- Delete `http_get` and its loop; every corpus request (arXiv API/abs, src, pdf, web
  routes, the index README) goes through `net.get(url, pace=limiter)`.
- `RateLimiter` stays as the pace adapter: arXiv 3 req/s and web ~1 req/s limiters are
  unchanged and still decide rate, including under the 4-worker pool (`net.get` calls
  `pace.wait()` per attempt, thread-safe limiter as before).
- Retry policy moves to the shared default (as in T2): 408/429/5xx retry honouring
  `Retry-After`, everything else final — including 404, which was already final for
  source/PDF fallback. Previously all non-404 statuses retried; that blanket set goes.
- `scripts/net.py` joins `INDEX_INPUTS`, so the gate's scratch copy carries it (the
  gate failed 3/3 without this on first run — the declaration is the mechanism).
- `classify_failure` learns `net.HttpError`: its `.status` maps through the same
  paywall/captcha/dead vocabulary the `HTTPError.code` branch used, so route rows
  keep their reasons.

## Verification

- Fake-transport probe: 404 stops after one attempt; 429 with `Retry-After` retries.
- `--index` regenerates byte-identical manifest fields; reproducibility gate 3/3.
- Grep: no `http_get` remains in `scripts/`.

## Out of scope

Pace values, batching, fallback order, manifest format.
