# The ADDNS stack

What the lab runs on, and why each piece was chosen. Every choice is constrained
by three things: the work is non-commercial and open source, the budget is
scarce, and the compute is a MacBook, a Mac mini and one RTX 3090.

## Models

| Use | Choice | Why |
|---|---|---|
| Reasoning, code, analysis, writing | Claude Opus (via Claude Code) | the agents in `.claude/agents/` are Claude Code subagents; no separate serving infrastructure to run |
| Protein structure / complex prediction, published | **Boltz**, OpenFold3 | permissively licensed, so output stays freely reusable |
| Structure prediction, scouting only | AlphaFold Server, ColabFold | free, zero setup, fine for checking a target or a handful of designs, not for campaign throughput. AlphaFold Server runs AlphaFold 3, whose output is for non-commercial use only and cannot be passed on freely. AlphaFold 2 weights are CC BY 4.0 and do not carry that limit |
| Backbone generation | RFdiffusion | permissive, the standard, runs in 24 GB for small binders |
| Sequence design | ProteinMPNN / LigandMPNN / SolubleMPNN | permissive; SolubleMPNN when E. coli expression comes next |
| Peptide-MHC presentation, published | **MHCflurry 2.0** | Apache-2.0 |
| Peptide-MHC, comparison only | NetMHCpan-4.1 | stronger, but academic-use-only; run it, publish on MHCflurry's numbers |

No model is fine-tuned or trained here. Training is the most expensive thing a
small lab can choose to do and almost never what limits a dry-lab result.

## Data

All public, all free, no institutional access needed.

| Data | Source | Licence note |
|---|---|---|
| CRISPR gene effect, ~1,100 lines | DepMap portal (quarterly) | CC BY 4.0, redistributable |
| Independent replication screens | Sanger Project Score / Cell Model Passports | **CC BY-NC-ND 4.0** per the Sanger DepMap data usage policy: non-commercial, no sharing of adapted versions. Analyse it, link to it, do not republish it; ask Sanger before releasing a derived dataset |
| Cell line omics | DepMap / CCLE | CC BY 4.0 |
| Patient mutation frequencies | cBioPortal, TCGA | prefer these; cBioPortal asks for attribution to the original study, and some studies restrict commercial use, so check each one |
| Patient mutation frequencies, comparison only | AACR GENIE | **no redistribution without written permission** from the GENIE Coordinating Center; report aggregate numbers, never the data |
| Recurrent hotspots | COSMIC | **carries redistribution conditions**; avoid as the basis of an open resource |
| Target tractability, chemistry | Open Targets, ChEMBL | open |
| HLA allele frequencies | Allele Frequency Net Database | per-site terms |
| Known epitopes | IEDB | open |
| Structures | RCSB PDB, AlphaFold DB | open |

## Tools and connectors

The lab does not build API clients it does not need. In order of preference:
an existing MCP connector, then a published client library, then `requests`.

Connectors worth having attached in Claude: **PubMed**, **bioRxiv**,
**ChEMBL**, **ClinicalTrials.gov**, and the Open Targets / cBioPortal /
UniProt / PDB skills. These remove most of the hand-written API code from the
lab's surface area, and none of them need an account.

The one piece of custom tooling is `lab/orchestration/ledger.py`, because
nothing off the shelf enforces pre-registration.

## Orchestration

Deliberately small. A queue system, a workflow engine and a vector database are
all things a one-person lab can build instead of doing research.

- **Claude Code subagents** (`.claude/agents/`) are the unit of work: one agent
  per role, each with its own tool access and its own stopping rules.
- **Skills** (`.claude/skills/`) carry the procedures that must not be
  improvised — `research-run` is the important one.
- **`CLAUDE.md`** carries the rules that apply to every agent in the repository.
- **`Makefile` per pipeline** is the orchestrator. `make sweep` depends on
  `make sanity`, so the ordering constraint that matters is enforced by the
  build tool rather than by an agent remembering.
- **The ledger** is the state. Not a database — append-only markdown in git,
  which survives every tool in this list being replaced.
- **CI** runs `make test` on every push: the offline synthetic run with a known
  answer. If the statistics break, the build goes red the same day.

Scale this up only when it hurts. The next piece, if it is ever needed, is a
scheduled run that re-runs the sweep when a new DepMap release lands and opens
a PR with the diff.

## Compute and services

| | |
|---|---|
| Analysis (Problems 1 and 2) | Macs, CPU, zero marginal cost |
| Design (Problem 3) | RTX 3090, Linux or WSL2 |
| GPU rental | only when one validation pass exceeds ~2 weeks wall clock on the 3090, or a complex exceeds 24 GB. Rent by the hour first |
| Hosting | GitHub (code, data manifests, ledger), GitHub Pages (addns.in) |
| Preprints | bioRxiv — free, and the right venue for a first result |
| Data archival for a paper | Zenodo — free, gives a DOI, no institutional account needed |

Nothing in the stack requires a paid service beyond what Udit already has.

## What the lab is deliberately not using

- **A vector database / RAG over papers.** The literature is read by an agent
  with search tools, under citation verification. A private embedding index adds
  a layer that is wrong in ways nobody will notice.
- **A multi-agent swarm.** Agents here are called deliberately, one at a time,
  by a person or by a Makefile. Autonomous agents spawning agents produces
  volume, and volume is this field's problem, not its bottleneck.
- **A trained-from-scratch model of anything.** See above.
- **A LIMS, an ELN, a workflow engine.** There is no wet lab and one pipeline.
- **Docker, for now.** Conda environments plus pinned exports cover
  reproducibility at this scale. Revisit when someone outside the lab needs to
  reproduce a run and fails.

## What Udit has to set up himself

| Thing | Why it needs you |
|---|---|
| DepMap and Project Score downloads | both portals ask you to accept terms; a person accepts terms |
| Linux or WSL2 on the 3090 box, with NVIDIA drivers | one-time, and `setup-3090.sh` checks it rather than assuming it |
| RFdiffusion weights | `bash scripts/download_models.sh`, several GB, one time |
| A Zenodo account | only needed at first publication |
| A bioRxiv account | same |
| Decide the lesion | SMARCA4, ARID1A or STK11 — the one decision blocking the first real run |

No API keys are needed for any of it. If that changes, the key goes in the
environment and never in this repository.
