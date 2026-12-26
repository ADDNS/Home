# Machines and environments

Three machines, two environments, and a clean split between them.

| Machine | Runs | Does not run |
|---|---|---|
| MacBook | analysis, writing, literature, orchestration | anything CUDA |
| Mac mini | the long CPU jobs — the peptide-MHC sweep overnight | anything CUDA |
| RTX 3090 box (Linux or WSL2) | the entire design stack | — |

The split is not a preference. RFdiffusion, ProteinMPNN and AlphaFold are CUDA
software with no usable CPU or Metal path. The 3090 is the lab's only design
machine, and its 24 GB is a real limit: small binder design and validation of
small complexes fit; large complexes do not.

## Setting up

```bash
# Macs, and any analysis machine
conda env create -f lab/env/analysis.yml && conda activate addns-analysis

# the 3090 box
conda env create -f lab/env/design-cuda.yml && conda activate addns-design
bash lab/env/setup-3090.sh
```

`setup-3090.sh` refuses to continue if torch cannot see the GPU, which is the
single most common silent failure — a CUDA/driver mismatch gives you an
environment that imports cleanly and then runs on the CPU for three days.

## Reproducibility

These files are floored, not pinned, because they are for exploration. The
moment a run produces a result anyone will read:

```bash
conda env export --no-builds > lab/orchestration/runs/<entry>-env.yml
```

and reference it from the ledger entry. The design tools record their commits in
`TOOL_VERSIONS.txt`, written by `setup-3090.sh`; a design campaign cites that
file.

## When to stop using this hardware

The honest trigger for renting GPU, so it is a decision and not a mood: when one
validation pass over a single design campaign takes more than about two weeks of
wall clock on the 3090, or when the target complex no longer fits in 24 GB.
Before that point rented hours buy nothing. When it fires, rent by the hour
first; buy a card only once you are renting every week.
