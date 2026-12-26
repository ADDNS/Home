# Selective dependency sweep

Which genes are essential *only* in cell lines carrying a chosen driver lesion,
required to agree across two independent CRISPR screening programmes.

This is Problem 1 of the ADDNS research plan: no GPU, no collaborator, no
budget, and the cheapest validation handoff of the three.

## Run it in thirty seconds, offline

```bash
pip install pandas numpy scipy statsmodels pyyaml   # once
cd lab/pipelines/dependency
make test
```

That generates a synthetic screen with a known answer planted in it and runs the
full pipeline over it. You should see `SMARCA2` and `ARID1B` recovered at rank 1
in both datasets. No download, no account, no network.

## Then the real thing

```bash
make check                    # what to download, from where, in what shape
# ... download by hand, once ...
python fetch.py --record --release 24Q4   # pin the data version, commit MANIFEST.json
make sanity                   # positive controls on the real data
make sweep LESION=SMARCA4_loss
```

`make sweep` depends on `make sanity`, so a sweep cannot be run on a pipeline
whose positive controls have not just passed.

## What each file is

| File | What it does |
|---|---|
| `config.yaml` | Every threshold and lesion definition. Change thresholds here, in a commit, with a reason. |
| `fetch.py` | Checks inputs are present, prints where each comes from, records SHA256 + release into `MANIFEST.json`. Downloads nothing deliberately. |
| `harmonize.py` | Loads both datasets onto shared identifiers. Cross-dataset ID alignment lives here and nowhere else. |
| `sweep.py` | The statistics: per-gene lineage-adjusted test, BH-FDR, per-dataset filters, cross-dataset intersection. |
| `sanity_check.py` | Positive controls, with an exit code. |
| `synthetic.py` | Fake data with a known answer, for testing offline. |

## The three design decisions that make this credible

**Lineage adjustment.** Lesions concentrate in tissues — SMARCA4 loss in lung,
ARID1A loss in ovarian and gastric — so an unadjusted comparison mostly
rediscovers lineage and returns a list of tissue marker genes. The synthetic
data contains ten genes that are essential in lung regardless of lesion status.
Unadjusted, their best raw effect difference is −0.38, which clears the −0.20
reporting threshold. Adjusted, their best coefficient is −0.018 at FDR 0.96.
That gap is the whole reason the covariate is there, and it is checked every
time `make test` runs.

**The non-carrier filter.** A gene essential in *every* line is not a selective
dependency, it is a ribosome. `min_mean_effect_in_noncarriers` drops them. This
is the most common false positive in published synthetic-lethal screens.

**Replication, honestly labelled.** A hit must clear the bar in Broad DepMap and
in Sanger Project Score independently. But the two programmes share a
substantial fraction of their cell lines, so part of what you are measuring is
reproducibility of a measurement rather than replication in fresh samples.
`python harmonize.py` prints the overlap. State the shared-line count in the
paper and claim the weaker of the two words.

## What this pipeline cannot tell you

It ends at a hypothesis. A dependency that is real in a dish can vanish in a
body — immune context, stroma, metabolism. Nothing in this repository
establishes that a hit is causal, druggable, or survives in a patient. The
output is a ranked list to hand to a lab, with the validation experiment named.
