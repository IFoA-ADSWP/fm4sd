#!/usr/bin/env python3
"""check_digests.py — the citable-evidence gate for references/summaries/ (#80, decided 2026-12-29).

Owner ruling: a positive claim in a digest must carry the quoted sentence or table,
its location (section/page), the version read, and the licence posture per source
entry; a negative (corpus-scope) claim must carry a search log (terms, corpus
version, date, exclusions). Missing required fields HARD FAIL — no grandfathering.

Each digest (every summaries/*.md except the README index) must end with an
``## Evidence`` block carrying non-empty ``Version read:``, ``Licence:``,
``Location:`` and ``Quoted evidence:`` fields; the file must contain at least one
blockquote or table; where the manifest pins a revision for the digest's slug the
Version line must state it. A corpus-scope uniqueness claim additionally requires
a ``Search log:`` line. SWEEPS.md, the negative-claim record, must carry the
search-log fields and keep a reproducible grep command per sweep question.

Run standalone (`python3 scripts/check_digests.py`) or via the gate
(`check_reproducibility.py` check 4). Exit 1 on any failure.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import manifest as manifest_store  # noqa: E402

REPO = Path(__file__).resolve().parent.parent
SUMMARIES = REPO / "references" / "summaries"
MANIFEST = REPO / "references" / "manifest.json"

FIELDS = ("Version read:", "Licence:", "Location:", "Quoted evidence:")
# A digest file stem need not be the manifest slug (the credit-risk review's file
# name is shortened); map the known cases explicitly rather than guessing.
SLUG_ALIASES = {
    "tabular-foundation-models-credit-risk":
        "tabular-foundation-models-for-credit-risk-prediction-a-dedicated-review-and-empi",
}
UNIQUENESS = re.compile(
    r"only (?:paper|route) (?:found|in the corpus)"
    r"|no (?:independent replication|published counterpart) (?:found|[^.]*corpus)"
    r"|the one paper in the corpus"
    r"|nothing in the (?:ML )?index",
    re.IGNORECASE,
)


def evidence_block(text: str) -> str | None:
    """The `## Evidence` section, to end of file, or None when absent."""
    m = re.search(r"^## Evidence\s*$", text, re.MULTILINE)
    return text[m.start():] if m else None


def check_digest(path: Path, revs: dict[str, int]) -> list[str]:
    """Failures for one digest file; empty when it passes."""
    failures: list[str] = []
    text = path.read_text(encoding="utf-8")
    block = evidence_block(text)
    if block is None:
        return [f"{path.name}: missing `## Evidence` block (citable standard, #80)"]
    for field in FIELDS:
        m = re.search(rf"^- {re.escape(field)}\s*(\S.*)$", block, re.MULTILINE)
        if not m:
            failures.append(f"{path.name}: Evidence block missing field `{field}`")
    if not (re.search(r"^> ", text, re.MULTILINE) or re.search(r"^\|.*\|$", text, re.MULTILINE)):
        failures.append(f"{path.name}: no quoted evidence (blockquote or table) in file")
    slug = SLUG_ALIASES.get(path.stem, path.stem)
    if slug in revs:
        m = re.search(r"^- Version read:\s*(\S.*)$", block, re.MULTILINE)
        if m and f"v{revs[slug]}" not in m.group(1):
            failures.append(
                f"{path.name}: Version read does not state manifest pin v{revs[slug]}")
    body = text[: text.find("## Evidence")]
    if UNIQUENESS.search(body) and "Search log:" not in block:
        failures.append(
            f"{path.name}: corpus-scope uniqueness claim without a Search log: line")
    return failures


def check_sweeps(path: Path) -> list[str]:
    """SWEEPS.md is the negative-claim record: it must keep its reproducible log."""
    failures: list[str] = []
    text = path.read_text(encoding="utf-8")
    for field in ("Terms:", "Corpus:", "Date:", "Exclusions:"):
        if not re.search(rf"{re.escape(field)}\s*\S", text):
            failures.append(f"SWEEPS.md: search log missing `{field}` (negative claims, #80)")
    questions = re.findall(r"^## Q\d+\.", text, re.MULTILINE)
    commands = re.findall(r"fm4sd_search\.py grep", text)
    if len(commands) < len(questions):
        failures.append(
            f"SWEEPS.md: {len(questions)} sweep questions but {len(commands)} "
            "reproducible grep commands")
    return failures


def main() -> int:
    failures: list[str] = []
    _, entries, _ = manifest_store.read(MANIFEST)
    revs = {e["slug"]: e["arxiv_rev"] for e in entries if e.get("arxiv_rev") and e.get("slug")}
    digests = sorted(p for p in SUMMARIES.glob("*.md") if p.name != "README.md")
    for path in digests:
        failures.extend(check_sweeps(path) if path.name == "SWEEPS.md"
                        else check_digest(path, revs))
    for failure in failures:
        print(f"  FAIL {failure}")
    checked = len(digests)
    if failures:
        print(f"digest evidence: {len(failures)} failure(s) across {checked} digests")
        return 1
    print(f"digest evidence: all {checked} digests carry version, licence, "
          "location and quoted evidence (#80)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
