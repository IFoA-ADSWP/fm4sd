# Which digest claims are load-bearing, and do they hold? (#82)

Research for ticket #82 (wayfinder map #78), applying the citable standard decided on
#80. Evidence base: `scripts/check_digests.py` output on `agent/digest-evidence-gate`
(all 15 digests pass field-presence), the digests' own evidence blocks, and
`research/comparison-coverage.md` (branch `research/comparison-coverage`) for which
claims the comparison section actually cites (C1–C7). `papers/` payload is absent in
this worktree, so no claim below was re-read against source text; "needs source" means
exactly that re-read is still owed before citation.

**Verdict rule.** *Holds* — the digest body itself carries a blockquote or numeric
table supporting the claim as cited, with its caveats recorded in-digest. *Needs
source* — paraphrase only, abstract-only quotation, pointer-only narrowing, or a
project-internal figure cited without its record: re-read `papers/<slug>/text.txt`
at the pinned version before citing. *Withdraw* — the claim as originally stated was
already retracted/narrowed in the 2026-10-31 #52 review (recorded in-digest as
"Note 2026-10-31 (#53)"); cite only the narrowed form, and that form is *needs
source* unless noted.

## Headline result

The comparison section's load-bearing claims split cleanly by evidence density.
Citable today (with in-digest caveats): the insurance-pricing frequency result, the
actuarial tail/family claims as narrowed, the BAPS HIGGS table, the modded-nanoTabPFN
ledger, and the closedloop "strong base degrades" blockquote. Everything resting on
the eight paraphrase-only digests (`finetuningtfm`, `nanotabpfn`, `tabdpt`, `tabicl`,
`tabpack`, `tabpfnv2closerlook`, `tabular-foundation-models-credit-risk`, `tacticl`)
is **not yet citable at the number level** — the numbers are digest-asserted. C2
(the p99 tail-failure statistic, 0.04 → 2.47) additionally rests on an unvalidated
project statistic per `comparison-coverage.md`, independent of digest evidence.

## Per-digest verdicts

### `tabpfn-insurance-pricing.md` — strongest evidence density (C1)

| Claim | Verdict | Basis |
|---|---|---|
| GLM beats XGBoost and TabPFN-v3 on frequency (Poisson deviance 0.296/0.551 vs 0.344/0.583, 0.343/0.626) | **holds** | Table + blockquotes in body; caveats in-digest (v2.6/v3 not v3.5, untuned both sides, MTPL only, orderings not levels) |
| No offset/weights/exposure/distribution-specific loss in TabPFN | **holds** | Blockquote ("supports neither an offset nor observation weights") |
| Context size / RMSE does not close the gap | **holds** | Table + blockquote ("does not seem to affect RMSE values much") |
| Severity ordering (v3 best BE, XGBoost best FR, outlier-driven) | needs source | Paraphrase over quoted framing; digest itself flags abstract overstatement |

### `actuarial.md` (C1, C4, C5, C6)

| Claim | Verdict | Basis |
|---|---|---|
| Parametric family gives very good tail-quantile/reserve estimates (Bølviken & Haff) | **holds** | Blockquote; caveat recorded (small samples, heavy tails; our regime untested) |
| "Distribution family is not the lever" (F18) | **holds as narrowed** | Digest narrows to linear family only; EMTboost blockquote shows nonlinear zero-inflated Tweedie exists. Un-narrowed form: **withdraw** |
| Hurdle more flexible/robust than Tobit; Tobit = probit-hurdle special case | **holds** | Blockquote; caveat recorded (biomedical data, corroboration only) |
| "CatBoost best for auto claim frequency" as consensus | **withdraw** (as consensus) | #53 note in digest: one paper, two datasets, three libraries; single-paper claim itself needs source |
| "Actuarial literature does not evaluate TFMs" | **withdraw** | #52/#53: it reviews TFMs (2609.14576) but does not evaluate their tails; the narrowed form is the C6 search record — needs source until that digest exists |

### `baps.md` (C2)

| Claim | Verdict | Basis |
|---|---|---|
| 512 prototypes, ~1,953:1 compression, HIGGS balanced accuracy 0.670–0.697, ECE, Wilcoxon p=0.031 | **holds** | Numeric table in body; caveat recorded (ratio vs 1M rows only; 2 of 5 benchmarks reported) |
| Beats single-context baselines; SUSY 0.782 outright | needs source | HIGGS part table-backed; SUSY figure paraphrase only |
| "Only paper found in the corpus that speaks directly to a live blocker" | needs source | Corpus-scope uniqueness; search log now points at SWEEPS.md sweep — reproducible as a sweep record, but the sweep predates corpus growth to 440 entries |
| ECE as calibration support for tail claims | **withdraw** | #53 note: ECE ≠ tail calibration; use T-calibration/pinball instruments (pointer only) |

### `closedloop-priorselect.md` (C3)

| Claim | Verdict | Basis |
|---|---|---|
| Prior injection into an already-strong base degrades it 4–9×, ranking reversal | **holds** | Blockquote; caveat recorded (different PFN family/task; cross-lineage 2.75× is descriptive per paper) |
| Three-condition regularity for prior-injection gains | needs source | Paraphrase of 9 experiments; digest itself: empirical induction, single instance per condition, conditions 2–3 inseparable |
| "98.7% of calibrated Bayes ceiling" → no prior-injection gain predicted here (F32) | needs source | Table mixes paper claims with project figures (F32); C3 has no support in the 48-entry comparison block (`comparison-coverage.md`) — rests on project measurement + this digest |
| Support-boundary theorem vs representation/information wall distinction | needs source | Table + paraphrase; the F30 R²≈0.047 project figure is cited without its record in-digest |

### `modded-nanotabpfn.md` (C7)

| Claim | Verdict | Basis |
|---|---|---|
| Ledger record 0.76 min / ~98× (live repo) superseding paper's 0.92 min | **holds** | Records table 1–11 in body; caveat recorded (cite 0.76; warm compile cache; record 11 ≈ half a sigma) |
| SDPA + LR changes 54.41 → 10.10 min (≈5×) | **holds** | Table-derived, ledger-backed |
| Target = GBDT-beating performance | **withdraw** | #53 note: target is Random-Forest-matched; RF parity ≠ GBDT parity |
| Scope limits (subsampled TabArena, classification only) | **holds** | Stated limitations, no extrapolation in digest |

### `temporal-tabular-shift.md`

| Claim | Verdict | Basis |
|---|---|---|
| Identifiability wall (diameter irreducible from unlabeled data, invariant in n) | needs source | Paraphrase + short inline quotes; digest's own [proven]/[partial]/[conjecture] tags must travel with any citation |
| Mapping to F30/F16 project figures | needs source | Table present, but figures are project-internal without record in-digest |
| "Proof that F30's ceiling is fundamental" | **withdraw** (digest itself forbids it) | Different obstruction (identifiability vs no-signal covariates), different regime (streaming drift vs shuffled folds) — digest's non-claim is correct and should be quoted verbatim if cited |

### Paraphrase-only digests — headline numbers need source before citation

| Digest | Load-bearing claim(s) | Verdict |
|---|---|---|
| `finetuningtfm.md` | Full finetuning wins / most practical for TabPFN v2; query–key mechanism; SOTA IID, unstable under temporal shift, ≤50K objects | needs source (no numbers in digest; abstract-only evidence) |
| `nanotabpfn.md` | 356,066 params (project measurement — cite the measurement record, not the digest); hard cap 80,000×150×5 | needs source (cap paraphrase; param count is project-measured) |
| `nanotabpfn.md` | "Matches k-NN/DT/RF within 1 minute", 160,000× speedup | needs source; GBDT/tuning-parity reading **withdraw** (#53) |
| `tabdpt.md` | Real+SSL > synthetic at every epoch; first scaling-law analysis (33K–78M params); beats TabPFN v2 on CC18 | needs source (paraphrase only, no numbers) |
| `tabicl.md` | On par with TabPFN v2, 1.5× small / 3–10× large faster; beats TabPFN v2 + CatBoost >10K rows | needs source (numbers paraphrased, no table) |
| `tabicl.md` | "Closest published support that TFMs beat GBDT" | **withdraw** (#52 headline case; 2305.02997 contests as generalisation. TabICL's >10K result itself stands, needs source) |
| `tabpack.md` | On par with tuned priors at defaults; faster than tuning baselines on GPU | needs source (no numbers); digest's transfer-to-TFM-config conjecture must not be cited as a finding |
| `tabpfnv2closerlook.md` | Inferred-not-memorised attributes; frozen extractor; divide-and-conquer scaling; high-dim/many-category limits | needs source (finding 2 explicitly qualitative; v2 only) |
| `tabular-foundation-models-credit-risk.md` | GBDT strongest ML benchmark; linear models regulatory reference | needs source (abstract sentence quoted; body paraphrase). "Pays off in small-data" is labelled conjecture in digest — cite only as conjecture |
| `tacticl.md` | Up to 85% layers substitutable, cost ~linear in dropped layers | needs source (paraphrase only; threshold is paper's own) |
| `tacticl.md` | Distillation converts IC→IW, "sharp and often irreversible" | needs source (short inline quotes only) |

## What "needs source" concretely requires

For each needs-source claim: re-read `papers/<slug>/text.txt` at the manifest-pinned
version, and either (a) add the blockquote/table + section/page locator to the digest
body (the gate then evidences it), or (b) downgrade the claim in the digest to match
the evidence it actually carries. The eight paraphrase-only digests are the work
queue; `tabpfn-insurance-pricing.md` is the worked example of the target density.

## Scope note

Claims in `SWEEPS.md`/`README.md` (C6's negative, Q1–Q6) are out of this ticket's
digest scope except where they carry C-claims above; their search logs were assessed
by the #80 gate (SWEEPS trailer present, per-question commands present). Project
F-figures (F16/F18/F30/F31/F32) are cited by digests as internal record; verifying
them is outside #82 — every such citation above is marked needs-source for that
reason alone.
