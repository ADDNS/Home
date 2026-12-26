"""Load and harmonise the two CRISPR screen datasets onto shared identifiers.

This file exists because identifier alignment is the first thing that goes wrong
in this analysis, and when it goes wrong quietly the sweep still runs and the
answer is still wrong. Broad DepMap keys cell lines by ModelID (ACH-000001),
Sanger Project Score keys them by SIDM (SIDM00001), and the two name genes
slightly differently. Nothing downstream touches a raw file.

Expected layout under --data-dir (one directory per dataset):

    data/
      broad/
        gene_effect.csv   rows = model id, col 0 = id, other cols = gene effect
                          column names may be "SYMBOL (ENTREZ)"; the entrez part
                          is stripped
        model_info.csv    columns: model_id, lineage [, sanger_model_id]
        mutations.csv     columns: model_id, gene, variant_class
        deletions.csv     columns: model_id, gene      (deep deletions only)
      sanger/
        ... same four files, model ids in that dataset's own namespace ...

Nothing here downloads anything. See fetch.py for where each file comes from.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import pandas as pd

# Variant classes counted as damaging. Deliberately conservative: missense is
# excluded because most missense variants in these genes are of unknown
# consequence, and including them dilutes the carrier group with lines that
# behave like non-carriers, which costs power and biases the effect toward zero.
DAMAGING = {
    "nonsense",
    "frame_shift_del",
    "frame_shift_ins",
    "frameshift",
    "splice_site",
    "stop_gained",
    "start_lost",
    "nonstop",
    "deletion",
}

_ENTREZ = re.compile(r"\s*\(\d+\)\s*$")


def clean_gene(col: str) -> str:
    """'SMARCA2 (6595)' -> 'SMARCA2'."""
    return _ENTREZ.sub("", str(col)).strip()


def _read(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise SystemExit(
            f"Missing {path}\nRun `python fetch.py --check` to see what is expected and where it comes from."
        )
    return pd.read_csv(path)


def load_screen(name: str, lesion_spec: dict, data_dir: Path):
    from sweep import ScreenData  # local import to avoid a cycle at import time

    d = Path(data_dir) / name
    eff = _read(d / "gene_effect.csv")
    eff = eff.set_index(eff.columns[0])
    eff.index.name = "model_id"
    eff.columns = [clean_gene(c) for c in eff.columns]
    # Duplicate symbols can appear after stripping entrez ids; keep the first
    # and say so rather than letting pandas raise later on a reindex.
    dups = eff.columns.duplicated()
    if dups.any():
        print(f"    note: {int(dups.sum())} duplicate gene symbols in {name}, keeping first")
        eff = eff.loc[:, ~dups]

    info = _read(d / "model_info.csv").set_index("model_id")
    lineage = info["lineage"].astype(str)

    carriers = call_lesion(d, lesion_spec)

    shared = eff.index.intersection(lineage.index)
    missing = len(eff.index) - len(shared)
    if missing:
        print(f"    note: {missing} screened lines in {name} have no model_info row, dropped")
    eff = eff.loc[shared]
    return ScreenData(
        name=name,
        effects=eff,
        lineage=lineage.loc[shared],
        carriers=carriers.reindex(shared).fillna(False).astype(bool),
    )


def call_lesion(dataset_dir: Path, spec: dict) -> pd.Series:
    """Which lines carry the lesion. Returns model_id -> bool."""
    gene = spec["gene"]
    criteria = set(spec.get("criteria", ["damaging_mutation", "deep_deletion"]))
    hits: set[str] = set()

    if "damaging_mutation" in criteria:
        mut = _read(dataset_dir / "mutations.csv")
        mut["gene"] = mut["gene"].map(clean_gene)
        vc = mut["variant_class"].astype(str).str.lower().str.replace(" ", "_")
        hits |= set(mut.loc[(mut["gene"] == gene) & vc.isin(DAMAGING), "model_id"])

    if "deep_deletion" in criteria:
        dele = _read(dataset_dir / "deletions.csv")
        dele["gene"] = dele["gene"].map(clean_gene)
        hits |= set(dele.loc[dele["gene"] == gene, "model_id"])

    info = _read(dataset_dir / "model_info.csv")
    return pd.Series(info["model_id"].isin(hits).values, index=info["model_id"].values)


def overlap_report(data_dir: Path, datasets: list[str]) -> None:
    """Print how the two datasets line up. Run this before trusting anything."""
    frames = {}
    for name in datasets:
        d = Path(data_dir) / name
        info = _read(d / "model_info.csv")
        eff = pd.read_csv(d / "gene_effect.csv", nrows=1)
        genes = {clean_gene(c) for c in eff.columns[1:]}
        frames[name] = (info, genes)
        print(f"{name}: {len(info)} models, {len(genes)} genes")

    a, b = datasets[0], datasets[1]
    info_a, genes_a = frames[a]
    info_b, genes_b = frames[b]
    print(f"shared genes: {len(genes_a & genes_b)}")

    if "sanger_model_id" in info_a.columns:
        mapped = info_a["sanger_model_id"].dropna()
        shared_lines = set(mapped) & set(info_b["model_id"])
        print(f"shared cell lines (via {a}.sanger_model_id): {len(shared_lines)}")
    else:
        print(
            f"No cross-dataset id column in {a}/model_info.csv. Add a sanger_model_id "
            "column (Cell Model Passports publishes the mapping) before comparing lines."
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Identifier harmonisation report")
    p.add_argument("--data-dir", type=Path, default=Path("data"))
    p.add_argument("--datasets", nargs="+", default=["broad", "sanger"])
    a = p.parse_args()
    overlap_report(a.data_dir, a.datasets)
