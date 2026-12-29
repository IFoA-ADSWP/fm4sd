# Plan — citable-digest evidence gate (2026-12-29)

Owner rulings on #80/#81 (2026-12-29): positive claims record quoted sentence/table +
location (section/page) + version read + licence posture per source entry; negative
claims record a search log (terms, corpus version, date, exclusions). Licence is per
source entry. Enforcement is a HARD FAIL gate; existing digests are remediated in the
same slice, no grandfathering. Grep stays sufficient until the corpus passes 1,500
entries or a needed query cannot be expressed by grep (semantic/ranked) — documented,
no prototype.

## Gate

`scripts/check_digests.py`, run as check 4 of `scripts/check_reproducibility.py`
(exit 1 on any failure; CI runs the same command):

- Every digest in `references/summaries/` except `README.md` carries an
  `## Evidence` block with non-empty `Version read:`, `Licence:`, `Location:` and
  `Quoted evidence:` fields.
- Quoted-evidence means the file contains at least one blockquote or table.
- Where the manifest pins a revision for the digest's slug, `Version read:` states
  that `vN`; the block is checked against the manifest, not just for presence.
- `SWEEPS.md` (the negative-claim log) must carry a `Search log:` trailer with
  terms/corpus/date/exclusions fields, and each sweep question keeps its
  reproducible `fm4sd_search.py grep` command.
- A digest making a corpus-scope uniqueness claim ("only paper", "no … found",
  "no published counterpart", "the one paper in the corpus") must carry a
  `Search log:` line in its Evidence block.

## Remediation (same slice)

Evidence blocks are filled mechanically from manifest truth (version pin, licence
posture per entry); no location or quotation is invented — `Location:` names the
digest sections carrying quoted evidence/table material plus the source text path,
and the four digests with no quotation at all (`finetuningtfm`, `tabpack`,
`nanotabpfn`, `tabular-foundation-models-credit-risk`) gain a verbatim abstract
quotation fetched from arXiv, located to the Abstract. Search-log lines point at
the sweep record that actually produced the claim (`SWEEPS.md`).

## Docs

Citable standard + retrieval trigger recorded in `PROVENANCE.md` (§Digests),
`docs/RESEARCH.md`, and `references/summaries/README.md`. `AGENTS.md` gate
description updated to four checks.

## Verification

`python3 scripts/check_reproducibility.py` (4/4, unpiped) and
`python3 scripts/check_digests.py` standalone; negative test: removing one
Evidence field makes the gate fail.
