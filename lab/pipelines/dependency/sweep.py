"""Selective-dependency sweep.

For one lesion, test every gene in the CRISPR screen for a difference in gene
effect between cell lines that carry the lesion and lines that do not, adjusting
for lineage, in each screen dataset independently. Then keep only the genes that
agree across datasets.

The adjustment for lineage is the part that matters. Lesions are not spread
evenly across tissues — SMARCA4 loss is concentrated in lung, ARID1A loss in
ovarian and gastric — so an unadjusted test mostly rediscovers lineage identity
and hands you a list of lineage marker genes that looks thrilling and is noise.

Usage:
    python sweep.py --lesion SMARCA4_loss
    python sweep.py --lesion SMARCA4_loss --data-dir data/synthetic
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests

import harmonize
import yaml


@dataclass
class ScreenData:
    """One screening dataset, already harmonised onto shared identifiers."""

    name: str
    effects: pd.DataFrame  # rows = model_id, cols = gene symbol, values = gene effect
    lineage: pd.Series  # model_id -> lineage string
    carriers: pd.Series  # model_id -> bool

    def describe(self) -> str:
        n_car = int(self.carriers.sum())
        return (
            f"{self.name}: {len(self.effects)} lines, {self.effects.shape[1]} genes, "
            f"{n_car} carriers / {len(self.effects) - n_car} non-carriers"
        )


def _design_matrix(lineage: pd.Series, carriers: pd.Series, min_lines: int) -> pd.DataFrame:
    """Intercept + lesion indicator + lineage dummies, rare lineages pooled."""
    counts = lineage.value_counts()
    pooled = lineage.where(lineage.map(counts) >= min_lines, "other")
    dummies = pd.get_dummies(pooled, prefix="lin", drop_first=True, dtype=float)
    # Drop lineage columns that are constant within the analysis set, and any
    # lineage dummy perfectly collinear with the lesion (a lineage where every
    # line carries it): with such a column the lesion coefficient is not
    # identified and statsmodels will silently return garbage.
    keep = []
    lesion = carriers.astype(float)
    for col in dummies.columns:
        v = dummies[col]
        if v.nunique() < 2:
            continue
        if np.allclose(v.values, lesion.values) or np.allclose(v.values, 1 - lesion.values):
            continue
        keep.append(col)
    X = pd.concat([lesion.rename("lesion"), dummies[keep]], axis=1)
    return sm.add_constant(X, has_constant="add")


def test_dataset(data: ScreenData, min_lines_per_lineage: int) -> pd.DataFrame:
    """Per-gene lesion effect, lineage-adjusted, with BH-FDR across genes."""
    X = _design_matrix(data.lineage, data.carriers, min_lines_per_lineage)
    car = data.carriers.values.astype(bool)

    rows = []
    for gene in data.effects.columns:
        y = data.effects[gene]
        ok = y.notna().values
        if ok.sum() < 20 or car[ok].sum() < 5 or (~car[ok]).sum() < 5:
            continue
        try:
            fit = sm.OLS(y[ok].values, X[ok].values.astype(float)).fit()
        except Exception:  # singular design for this gene's subset
            continue
        idx = list(X.columns).index("lesion")
        rows.append(
            {
                "gene": gene,
                "coef": fit.params[idx],           # adjusted carrier - non-carrier
                "pvalue": fit.pvalues[idx],
                "delta": y[car & ok].mean() - y[(~car) & ok].mean(),  # unadjusted
                "mean_in_carriers": y[car & ok].mean(),
                "mean_in_noncarriers": y[(~car) & ok].mean(),
                "n_carriers": int((car & ok).sum()),
                "n_noncarriers": int(((~car) & ok).sum()),
            }
        )

    res = pd.DataFrame(rows)
    if res.empty:
        return res
    res["fdr"] = multipletests(res["pvalue"].values, method="fdr_bh")[1]
    # Rank by evidence for a *selective* dependency: significant and negative.
    res["rank_score"] = np.where(res["coef"] < 0, -np.log10(res["pvalue"] + 1e-300), 0.0)
    res = res.sort_values("rank_score", ascending=False).reset_index(drop=True)
    res["rank"] = np.arange(1, len(res) + 1)
    res.insert(0, "dataset", data.name)
    return res


def apply_filters(res: pd.DataFrame, t: dict) -> pd.DataFrame:
    """The per-dataset bar a gene must clear to be called a candidate."""
    if res.empty:
        return res
    return res[
        (res["fdr"] <= t["fdr"])
        & (res["coef"] < 0)
        & (res["delta"] <= -t["min_effect_delta"])
        & (res["mean_in_carriers"] <= t["max_mean_effect_in_carriers"])
        & (res["mean_in_noncarriers"] >= t["min_mean_effect_in_noncarriers"])
    ].copy()


def intersect(per_dataset: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Genes that pass in every dataset, with the same sign. This is the result."""
    names = list(per_dataset)
    if any(per_dataset[n].empty for n in names):
        return pd.DataFrame()
    merged = None
    for n in names:
        d = per_dataset[n].set_index("gene").add_suffix(f"_{n}")
        merged = d if merged is None else merged.join(d, how="inner")
    if merged is None or merged.empty:
        return pd.DataFrame()
    merged["mean_delta"] = merged[[f"delta_{n}" for n in names]].mean(axis=1)
    merged["worst_fdr"] = merged[[f"fdr_{n}" for n in names]].max(axis=1)
    return merged.sort_values("mean_delta").reset_index()


def run(lesion: str, config: dict, data_dir: Path, out_dir: Path) -> dict:
    t = config["thresholds"]
    spec = config["lesions"][lesion]
    out_dir.mkdir(parents=True, exist_ok=True)

    per_dataset_full, per_dataset_hits = {}, {}
    for name in config["datasets"]:
        data = harmonize.load_screen(name, spec, data_dir)
        print("  " + data.describe())
        if int(data.carriers.sum()) < spec["min_carriers"]:
            raise SystemExit(
                f"{name}: only {int(data.carriers.sum())} carriers, below min_carriers="
                f"{spec['min_carriers']}. Pick another lesion rather than lowering this."
            )
        full = test_dataset(data, t["min_lines_per_lineage"])
        full.to_csv(out_dir / f"{lesion}.{name}.all_genes.csv", index=False)
        per_dataset_full[name] = full
        per_dataset_hits[name] = apply_filters(full, t)
        print(f"  {name}: {len(per_dataset_hits[name])} genes pass the per-dataset bar")

    hits = intersect(per_dataset_hits)
    hits.to_csv(out_dir / f"{lesion}.replicated_hits.csv", index=False)

    summary = {
        "lesion": lesion,
        "datasets": config["datasets"],
        "thresholds": t,
        "n_hits_per_dataset": {k: int(len(v)) for k, v in per_dataset_hits.items()},
        "n_replicated": int(len(hits)),
        "top_replicated": hits["gene"].head(20).tolist() if not hits.empty else [],
        "control_ranks": {
            name: control_rank(full, config["positive_controls"].get(lesion))
            for name, full in per_dataset_full.items()
        },
    }
    (out_dir / f"{lesion}.summary.json").write_text(json.dumps(summary, indent=2))
    return summary


def control_rank(full: pd.DataFrame, control_gene: str | None) -> int | None:
    if control_gene is None or full.empty or control_gene not in set(full["gene"]):
        return None
    return int(full.loc[full["gene"] == control_gene, "rank"].iloc[0])


def load_config(path: Path) -> dict:
    return yaml.safe_load(path.read_text())


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--lesion", required=True)
    p.add_argument("--config", type=Path, default=Path(__file__).with_name("config.yaml"))
    p.add_argument("--data-dir", type=Path, default=None)
    p.add_argument("--out-dir", type=Path, default=Path("results"))
    a = p.parse_args()
    cfg = load_config(a.config)
    data_dir = a.data_dir or Path(cfg["data_dir"])
    print(f"Sweep: {a.lesion}  (data: {data_dir})")
    s = run(a.lesion, cfg, data_dir, a.out_dir)
    print(f"\n{s['n_replicated']} replicated candidate(s): {', '.join(s['top_replicated']) or '-'}")
    print(f"Written to {a.out_dir}/")


if __name__ == "__main__":
    main()
