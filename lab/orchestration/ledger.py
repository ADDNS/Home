"""The run ledger: one append-only markdown file per research run.

Why this exists. The failure mode of agent-driven research is not a wrong
calculation, it is an unrecorded one: twenty runs happen, the three that looked
good get written up, and nobody — including the person who ran them — can later
say how many questions were asked. That is how a lab produces a confident wrong
answer while every individual step looks careful.

So: a run that is not in the ledger did not happen, and a result from an
unregistered run is not reportable. Entries are registered *before* the run,
with the question and the thresholds fixed, and closed afterwards whatever the
outcome, including nothing-found.

    python ledger.py new --title "SMARCA4 sweep, 24Q4" --question "..." --kind analysis
    python ledger.py list
    python ledger.py list --open
"""

from __future__ import annotations

import argparse
import datetime as dt
import re
import subprocess
from pathlib import Path

ENTRIES = Path(__file__).parent / "runs"

TEMPLATE = """# {title}

- **id**: {rid}
- **registered**: {date}
- **kind**: {kind}
- **status**: open
- **commit at registration**: {commit}

## Question

{question}

## Registered before the run

State these now. Changing any of them later means a new entry, not an edit.

- **Hypothesis / what is being tested**:
- **Data and pinned release**:
- **Thresholds** (point at the config file and commit, do not retype them):
- **Positive controls and what passing looks like**:
- **What a negative result looks like**: <!-- if you cannot answer this, the
  question is not yet a question -->
- **Number of tests this run will perform**:

## What actually happened

<!-- Filled in after the run. Include failures, crashes, restarts and anything
you changed mid-way. If you changed something mid-way, this entry is void and
you open a new one. -->

## Result

<!-- Including "nothing passed the filters", which is a result and gets written
up exactly like any other. -->

## Referee

<!-- Verdict from the referee agent: void / not supported / supported with
limits / cannot judge. Paste its reasoning, not a summary of it. -->

## What a human decided here

<!-- Every point where a person chose something: which lesion, whether to
spend, whether to publish, whether a limit was acceptable. Name the decision
and the date. If this section is empty for a run that produced a public claim,
something has gone wrong. -->

## Limits

<!-- What this run cannot establish. Always non-empty. -->
"""


def _commit() -> str:
    try:
        return subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            capture_output=True, text=True, check=True, cwd=Path(__file__).parent,
        ).stdout.strip()
    except Exception:
        return "unknown"


def slugify(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:48]


def new(title: str, question: str, kind: str) -> Path:
    ENTRIES.mkdir(parents=True, exist_ok=True)
    date = dt.date.today().isoformat()
    rid = f"{date}-{slugify(title)}"
    path = ENTRIES / f"{rid}.md"
    if path.exists():
        raise SystemExit(f"{path} already exists. Pick another title; entries are not edited.")
    path.write_text(
        TEMPLATE.format(
            title=title, rid=rid, date=date, kind=kind,
            commit=_commit(), question=question or "<!-- fill this in before running -->",
        )
    )
    print(f"registered {path}\nFill in the 'Registered before the run' section BEFORE running anything.")
    return path


def entries() -> list[tuple[str, str, str]]:
    out = []
    for p in sorted(ENTRIES.glob("*.md")):
        text = p.read_text()
        status = re.search(r"\*\*status\*\*:\s*(\w+)", text)
        title = re.search(r"^#\s+(.+)$", text, re.M)
        out.append((p.stem, title.group(1) if title else p.stem,
                    status.group(1) if status else "?"))
    return out


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("new")
    n.add_argument("--title", required=True)
    n.add_argument("--question", default="")
    n.add_argument("--kind", default="analysis", choices=["analysis", "design", "literature", "infra"])
    l = sub.add_parser("list")
    l.add_argument("--open", action="store_true", dest="only_open")
    a = p.parse_args()

    if a.cmd == "new":
        new(a.title, a.question, a.kind)
        return

    rows = [r for r in entries() if not a.only_open or r[2] == "open"]
    if not rows:
        print("no entries")
        return
    for rid, title, status in rows:
        print(f"{status:8} {rid}  {title}")
    print(f"\n{len(rows)} entr{'y' if len(rows)==1 else 'ies'}")


if __name__ == "__main__":
    main()
