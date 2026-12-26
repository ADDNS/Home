#!/usr/bin/env bash
# Set up the design machine. Run after `conda activate addns-design`.
#
# This clones the design tools rather than installing them from a package index,
# because the published versions lag the repositories and because a campaign
# must record the exact commit it ran. The commit hashes are written to
# lab/env/TOOL_VERSIONS.txt — commit that file, and cite it in ledger entries.
#
# Weights are NOT downloaded here. RFdiffusion and ProteinMPNN weights are
# permissively licensed and fetched by their own scripts; AlphaFold 3 weights are
# non-commercial and are a deliberate human decision (see lab/AUTONOMY.md), so
# this script will not pull them for you.

set -euo pipefail

TOOLS_DIR="${ADDNS_TOOLS_DIR:-$HOME/addns-tools}"
VERSIONS_FILE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/TOOL_VERSIONS.txt"

echo "== checking the GPU =="
if ! command -v nvidia-smi >/dev/null; then
  echo "nvidia-smi not found. This machine has no usable NVIDIA driver."
  echo "The design stack is CUDA-only; it will not run here. Stopping."
  exit 1
fi
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader

python - <<'PY'
import sys
try:
    import torch
except ImportError:
    sys.exit("torch not importable. Create the environment first: conda env create -f lab/env/design-cuda.yml")
if not torch.cuda.is_available():
    sys.exit("torch cannot see the GPU. Usually a CUDA/driver version mismatch; check nvidia-smi against pytorch-cuda in design-cuda.yml.")
free, total = torch.cuda.mem_get_info()
print(f"torch sees {torch.cuda.get_device_name(0)}, {total/1e9:.1f} GB total, {free/1e9:.1f} GB free")
if total < 20e9:
    print("WARNING: under 20 GB. Small binder design will fit; larger complexes will not.")
PY

mkdir -p "$TOOLS_DIR"
cd "$TOOLS_DIR"

clone() {  # clone <name> <url>
  if [ -d "$1" ]; then
    echo "-- $1 already present, leaving as is"
  else
    echo "-- cloning $1"
    git clone --depth 1 "$2" "$1"
  fi
}

echo
echo "== design tools (permissively licensed) =="
clone RFdiffusion  https://github.com/RosettaCommons/RFdiffusion.git
clone ProteinMPNN  https://github.com/dauparas/ProteinMPNN.git
clone LigandMPNN   https://github.com/dauparas/LigandMPNN.git

echo
echo "== recording commits =="
{
  echo "# Tool versions for ADDNS design campaigns"
  echo "# recorded $(date -u +%Y-%m-%dT%H:%M:%SZ) on $(hostname)"
  for d in RFdiffusion ProteinMPNN LigandMPNN; do
    [ -d "$d" ] && printf '%-14s %s\n' "$d" "$(git -C "$d" rev-parse HEAD)"
  done
  echo "gpu            $(nvidia-smi --query-gpu=name --format=csv,noheader | head -1)"
  echo "driver         $(nvidia-smi --query-gpu=driver_version --format=csv,noheader | head -1)"
} > "$VERSIONS_FILE"
cat "$VERSIONS_FILE"

cat <<'EOF'

== still to do by hand ==
1. RFdiffusion weights:  cd RFdiffusion && bash scripts/download_models.sh
   (permissive; several GB)
2. ProteinMPNN ships its weights in the repository. Nothing to download.
3. Folding for validation: `boltz` is installed in the environment and is
   permissively licensed. Use it for anything that will be published.
   AlphaFold 3 weights are non-commercial — ADDNS may use them, but output that
   touched them cannot be passed on as freely reusable. That is a human
   decision, per lab/AUTONOMY.md, and this script will not make it for you.
4. Commit lab/env/TOOL_VERSIONS.txt.
EOF
