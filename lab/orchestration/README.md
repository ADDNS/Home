# Run ledger

Append-only markdown in git, one file per research run, in `runs/`.

```bash
python lab/orchestration/ledger.py new --title "SMARCA4 sweep, 24Q4" \
       --question "Which genes are selectively essential in SMARCA4-deficient lines?"
python lab/orchestration/ledger.py list --open
```

An entry is registered **before** the run, with the question, the data release,
the thresholds (by reference to a commit, never retyped), the positive controls,
and — the part that does the work — what a negative result would look like.

Entries are not edited to match what happened. If anything changed mid-run, the
entry is closed as void with the reason and a new one is registered.

Every entry is closed, including the ones that found nothing. A ledger where
every run found something is evidence of a broken process.

See `.claude/skills/research-run/SKILL.md` for the full procedure, and
`runs/2026-12-26-pipeline-shakedown-on-synthetic-data.md` as the worked example.
