"""Positive controls. Run this before believing any sweep output.

The field already agrees that SMARCA4-deficient lines depend on the paralog
SMARCA2, and ARID1A-mutant lines on ARID1B. A pipeline that does not recover
those two is not a pipeline that found nothing — it is a pipeline that is
broken, and its novel hits are artefacts.

This is the check that separates a credible first result from a wrong one, so
it is a script with an exit code rather than a paragraph in a README, and the
sweep is wired to refuse to publish without it (see Makefile).

Exit status 0 = controls recovered; 1 = do not trust this run.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import sweep


def check(lesion: str, config: dict, data_dir: Path, out_dir: Path) -> bool:
    control = config["positive_controls"].get(lesion)
    if control is None:
        print(f"[skip] {lesion}: no positive control defined")
        return True

    max_rank = config["positive_control_max_rank"]
    print(f"\n[{lesion}] expecting {control} within rank {max_rank} in every dataset")
    summary = sweep.run(lesion, config, data_dir, out_dir)

    ok = True
    for ds, rank in summary["control_ranks"].items():
        if rank is None:
            print(f"  FAIL {ds}: {control} absent from results")
            ok = False
        elif rank > max_rank:
            print(f"  FAIL {ds}: {control} ranked {rank} (worse than {max_rank})")
            ok = False
        else:
            print(f"  pass {ds}: {control} ranked {rank}")

    replicated = set(summary["top_replicated"])
    if control not in replicated:
        print(f"  FAIL: {control} did not survive the cross-dataset filters")
        ok = False
    else:
        print(f"  pass: {control} replicates across {', '.join(summary['datasets'])}")

    # The lesion gene itself scoring as its own dependency means the carrier
    # call and the screen are consistent — informative, never a discovery.
    self_gene = config["lesions"][lesion]["gene"]
    if self_gene in replicated:
        print(f"  note: {self_gene} is its own hit, as expected; drop it from any reported list")
    return ok


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--config", type=Path, default=Path(__file__).with_name("config.yaml"))
    p.add_argument("--data-dir", type=Path, default=None)
    p.add_argument("--out-dir", type=Path, default=Path("results/sanity"))
    a = p.parse_args()
    cfg = sweep.load_config(a.config)
    data_dir = a.data_dir or Path(cfg["data_dir"])

    results = {les: check(les, cfg, data_dir, a.out_dir) for les in cfg["positive_controls"]}
    print("\n" + "=" * 60)
    for les, ok in results.items():
        print(f"{'PASS' if ok else 'FAIL'}  {les}")
    if not all(results.values()):
        print("\nControls failed. Fix the pipeline before running or reporting any sweep.")
        sys.exit(1)
    print("\nControls recovered. Sweep output can be looked at — not yet believed.")


if __name__ == "__main__":
    main()
