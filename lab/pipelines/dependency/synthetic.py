"""Generate a small synthetic screen in the real file layout.

Purpose: let the whole pipeline be run and tested in seconds, offline, before
either real dataset is downloaded — and let every change to the statistics be
checked against a case where the right answer is known.

The synthetic data deliberately contains the three things that break this
analysis in practice:

  1. a true selective dependency (the paralog) that the sweep must find;
  2. lineage confounding — carriers are concentrated in one lineage, and some
     genes are essential in that lineage for reasons unrelated to the lesion.
     An unadjusted test calls those genes hits. The adjusted test must not;
  3. pan-essential genes, essential everywhere, which are the most common false
     positive when the "not essential in non-carriers" filter is missing.

Usage:  python synthetic.py --out data/synthetic
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

LINEAGES = ["lung", "ovary", "gastric", "skin", "blood", "colorectal"]
TRUE_PAIRS = {"SMARCA4": "SMARCA2", "ARID1A": "ARID1B"}


def make_dataset(name: str, n_lines: int, seed: int, n_genes: int = 400) -> dict:
    rng = np.random.default_rng(seed)
    models = [f"{name.upper()[:3]}-{i:05d}" for i in range(n_lines)]

    # Lineage confounding: carriers of the lesion are concentrated in one lineage.
    lineage = rng.choice(LINEAGES, size=n_lines, p=[0.3, 0.2, 0.15, 0.15, 0.1, 0.1])

    genes = [f"GENE{i:04d}" for i in range(n_genes)]
    for g in list(TRUE_PAIRS) + list(TRUE_PAIRS.values()):
        genes.append(g)
    pan_essential = genes[:15]
    lineage_essential = genes[15:25]  # essential in lung, lesion or not

    rows = {}
    mutations, deletions = [], []
    carrier_flags = {lesion: np.zeros(n_lines, dtype=bool) for lesion in TRUE_PAIRS}

    for lesion_gene in TRUE_PAIRS:
        # 60% of carriers in lung, the rest spread: enough confounding to matter.
        p = np.where(lineage == "lung", 0.35, 0.08)
        carrier_flags[lesion_gene] = rng.random(n_lines) < p

    effects = rng.normal(0.0, 0.25, size=(n_lines, len(genes)))
    gi = {g: i for i, g in enumerate(genes)}

    for g in pan_essential:
        effects[:, gi[g]] = rng.normal(-1.0, 0.15, n_lines)
    for g in lineage_essential:
        effects[lineage == "lung", gi[g]] = rng.normal(-0.9, 0.2, int((lineage == "lung").sum()))

    for lesion_gene, paralog in TRUE_PAIRS.items():
        car = carrier_flags[lesion_gene]
        effects[car, gi[paralog]] = rng.normal(-0.85, 0.2, int(car.sum()))
        effects[~car, gi[paralog]] = rng.normal(-0.05, 0.2, int((~car).sum()))
        # The lesion gene itself is dead in carriers; it must not be reported
        # as a discovery, which is why self-hits are dropped in sanity_check.
        effects[car, gi[lesion_gene]] = rng.normal(0.0, 0.1, int(car.sum()))
        for m, is_car in zip(models, car):
            if not is_car:
                continue
            if rng.random() < 0.5:
                mutations.append({"model_id": m, "gene": lesion_gene, "variant_class": "nonsense"})
            else:
                deletions.append({"model_id": m, "gene": lesion_gene})

    rows["gene_effect"] = pd.DataFrame(effects, index=models, columns=genes).rename_axis("model_id")
    rows["model_info"] = pd.DataFrame({"model_id": models, "lineage": lineage})
    rows["mutations"] = pd.DataFrame(mutations, columns=["model_id", "gene", "variant_class"])
    rows["deletions"] = pd.DataFrame(deletions, columns=["model_id", "gene"])
    return rows


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, default=Path("data/synthetic"))
    a = p.parse_args()

    # Different seeds and sizes per dataset: a hit that only replicates because
    # both datasets are the same numbers is not a replication.
    for name, n, seed in [("broad", 420, 11), ("sanger", 300, 29)]:
        d = a.out / name
        d.mkdir(parents=True, exist_ok=True)
        tables = make_dataset(name, n, seed)
        tables["gene_effect"].to_csv(d / "gene_effect.csv")
        for key in ("model_info", "mutations", "deletions"):
            tables[key].to_csv(d / f"{key}.csv", index=False)
        print(f"wrote {d} ({n} lines)")


if __name__ == "__main__":
    main()
