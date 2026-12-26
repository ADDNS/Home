"""Check for the input files, record exactly which release they came from.

This script does not download anything, on purpose. Both portals change their
download URLs between releases and both ask you to accept terms, so a hardcoded
URL here would rot within a quarter and a script that silently fetched "the
latest" would make two runs of this pipeline non-comparable. You download once,
by hand; this records what you downloaded so a stranger can reproduce it.

    python fetch.py --check                 # what is missing, and where it lives
    python fetch.py --record --release 24Q4 # hash the files into data/MANIFEST.json

Commit MANIFEST.json. It is the pinned data version the result is attached to.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import date
from pathlib import Path

REQUIRED = ["gene_effect.csv", "model_info.csv", "mutations.csv", "deletions.csv"]

SOURCES = {
    "broad": {
        "portal": "https://depmap.org/portal/data_page/",
        "notes": [
            "Take the CRISPR (DepMap Public, Chronos) gene effect matrix -> gene_effect.csv",
            "Model.csv -> model_info.csv; rename ModelID->model_id and the lineage",
            "  column (OncotreeLineage in recent releases) -> lineage. Keep",
            "  SangerModelID as sanger_model_id: it is the cross-dataset key.",
            "OmicsSomaticMutations -> mutations.csv (model_id, gene, variant_class)",
            "OmicsCNGene, thresholded at deep deletion -> deletions.csv",
            "License: CC BY 4.0. Redistributable; cite the release.",
        ],
    },
    "sanger": {
        "portal": "https://score.depmap.sanger.ac.uk/downloads  and  https://cellmodelpassports.sanger.ac.uk/downloads",
        "notes": [
            "Project Score gene fitness (Chronos-scaled) -> gene_effect.csv",
            "Cell Model Passports model list -> model_info.csv (SIDM as model_id)",
            "Cell Model Passports mutation and CN summaries -> mutations/deletions",
            "The Passports model list also carries BROAD_ID: that is the other half",
            "  of the identifier mapping. Check the overlap before you trust a",
            "  'replication' — two datasets sharing 90% of their cell lines are not",
            "  independent, and the honest claim is reproducibility, not replication.",
            "License: CC BY-NC-ND 4.0 (Sanger DepMap data usage policy). Non-commercial;",
            "  do not republish the data or an adapted version of it.",
        ],
    },
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def check(data_dir: Path) -> bool:
    ok = True
    for ds, src in SOURCES.items():
        print(f"\n=== {ds} ===\n{src['portal']}")
        for note in src["notes"]:
            print("  " + note)
        for f in REQUIRED:
            p = data_dir / ds / f
            if p.exists():
                print(f"  [ok]      {p}  ({p.stat().st_size / 1e6:.1f} MB)")
            else:
                print(f"  [MISSING] {p}")
                ok = False
    return ok


def record(data_dir: Path, releases: dict[str, str]) -> None:
    manifest = {"recorded": date.today().isoformat(), "datasets": {}}
    for ds in SOURCES:
        files = {}
        for f in REQUIRED:
            p = data_dir / ds / f
            if not p.exists():
                raise SystemExit(f"Cannot record: {p} is missing. Run --check first.")
            files[f] = {"sha256": sha256(p), "bytes": p.stat().st_size}
        manifest["datasets"][ds] = {"release": releases.get(ds, "UNSPECIFIED"), "files": files}
    out = data_dir / "MANIFEST.json"
    out.write_text(json.dumps(manifest, indent=2))
    print(f"wrote {out} — commit this file")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data-dir", type=Path, default=Path("data"))
    p.add_argument("--check", action="store_true")
    p.add_argument("--record", action="store_true")
    p.add_argument("--release", default="", help="e.g. 24Q4 (applied to both datasets)")
    p.add_argument("--broad-release", default="")
    p.add_argument("--sanger-release", default="")
    a = p.parse_args()

    if a.record:
        record(
            a.data_dir,
            {
                "broad": a.broad_release or a.release,
                "sanger": a.sanger_release or a.release,
            },
        )
        return
    if not check(a.data_dir):
        raise SystemExit("\nSome inputs are missing. Download them, then rerun --check.")
    print("\nAll inputs present. Next: python fetch.py --record --release <version>")


if __name__ == "__main__":
    main()
