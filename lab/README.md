# ADDNS lab infrastructure

The machinery the lab does research with. Open, non-commercial, reproducible by
a stranger.

## Start here

```bash
pip install pandas numpy scipy statsmodels pyyaml   # once
cd lab/pipelines/dependency && make test
```

After the install, it takes seconds, offline, with no accounts. It generates a synthetic CRISPR screen
with a known answer planted in it and runs the full dependency pipeline over it.
If that passes, the stack works on your machine.

## What is here

| Path | What it is |
|---|---|
| [`STACK.md`](STACK.md) | every model, dataset, tool and service the lab uses, and why — plus what Udit has to set up by hand |
| [`AUTONOMY.md`](AUTONOMY.md) | where autonomous research actually fails, and the line between what an agent may do alone and what a human decides |
| [`pipelines/dependency/`](pipelines/dependency/) | Problem 1: selective dependency sweep across two independent CRISPR screens. Runnable now |
| [`orchestration/`](orchestration/) | the run ledger — pre-registration, and the record of every run including the ones that found nothing |
| [`env/`](env/) | conda environments for the Macs and the 3090, and a setup script that refuses to lie to you about the GPU |
| `../.claude/agents/` | the four agents: `dep-analyst`, `literature-scout`, `binder-designer`, `referee` |
| `../.claude/skills/research-run/` | how a run is registered, controlled, refereed and recorded |
| `../CLAUDE.md` | the rules every agent in this repository follows |

## The shape of it

One pipeline per research problem. Each pipeline has a `Makefile`, a config file
holding every threshold, positive controls with an exit code, and a synthetic
dataset so the whole thing can be tested offline in seconds.

Agents do the work; the Makefile enforces the ordering that matters; the ledger
records what was asked, before it is asked. A run that is not in the ledger did
not happen.

## The research the machinery is for

From the lab's first research plan, in priority order:

1. **A replicated selective dependency** for an undruggable driver — SMARCA4,
   ARID1A or STK11 loss — from DepMap and Sanger Project Score. No GPU, no
   collaborator, cheapest validation. **Built and runnable.**
2. **A public neoantigen atlas** for HLA alleles common in South Asia.
   CPU-only, unclaimed, locally meaningful. Next to build.
3. **De novo minibinders** against a tumour surface antigen, on the 3090.
   Starts once Problem 1 is written up.

Each ends at a hypothesis that a wet lab must test. That handoff is designed in
from the start: every result names the validation experiment, the cell lines and
the reagents, because that is what makes a lab say yes.

## The one thing to take from this

Every pipeline here is built to be able to return nothing. That is the whole
design. An agent given data and a question will always produce a ranked list;
the infrastructure exists so that a list means something when it appears.
