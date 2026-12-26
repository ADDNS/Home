# ADDNS

Open, non-commercial research lab. Neuroscience, drug discovery, human genome.
Everything here is public from the first commit.

This repository holds the lab's website (`index.html`, `charter.html`,
`research.html`, `lab.html`, `CNAME`) and its research
infrastructure (`lab/`). See `lab/README.md` for the stack and `lab/AUTONOMY.md`
for what an agent may do without a human.

## Rules for any agent working in this repository

**Positive controls before results.** Any analysis pipeline must recover a
result the field already agrees on before its novel output is looked at. If the
control fails, the run is void, not interesting. Never relax a threshold to make
a control pass; that inverts the point of the control.

**Thresholds live in config files, in commits.** Never tune a cutoff inline, in a
notebook, or mid-run to improve an answer. Changing a threshold is a scientific
decision and needs a commit message saying why.

**Pin the data.** Every result names the data release it came from. If the input
is not hashed into a manifest, the result is not reproducible and is not a result.

**Report the negative.** Runs that find nothing get written up and committed the
same way runs that find something do. A pipeline that only ever produces hits is
broken. Rejected designs get published alongside accepted ones.

**Licences are a design constraint, not paperwork.** ADDNS output must be freely
reusable by anyone. Prefer permissively licensed models and data: OpenFold3 or
Boltz over AlphaFold 3 weights for anything published, MHCflurry over NetMHCpan
for published numbers, cBioPortal/TCGA over COSMIC. AACR GENIE and Sanger DepMap
data may be analysed but not republished; see `lab/STACK.md`. Where a restricted
tool is better, run both and publish on the permissive one's numbers.

**Say what you did not check.** Every write-up states its own limits: what the
analysis cannot establish, what was assumed, what a wet lab would have to do.
An output that reads as more certain than the evidence is a worse failure here
than an output that finds nothing.

**Claims about papers get verified.** Never cite from memory. Check DOI, title,
authors, year and retraction status against the publisher's record.

## Humans decide these, always

Spending money, contacting a lab or a journal, publishing a public claim,
changing what counts as a hit, and deciding which problem the lab works on.
See `lab/AUTONOMY.md`.

## Conventions

- Python, `pandas`/`statsmodels` for analysis. No framework unless it earns itself.
- One pipeline per directory under `lab/pipelines/`, each with a `Makefile`
  whose `make test` runs offline in seconds on synthetic data.
- Results are written under `results/` and are not committed; the ledger entry
  and the manifest are.
