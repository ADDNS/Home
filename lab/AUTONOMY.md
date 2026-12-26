# What an agent may do alone, and where autonomous research actually fails

This is the document to read before trusting anything this lab's machinery
produces, including the parts of it that work.

## Where it fails, concretely

These are not hypothetical risks. They are the observed failure modes of
LLM-driven scientific analysis, and the infrastructure in this repository is
shaped around them.

**It will find something.** Given a dataset and a question, an agent will
produce a ranked list. It almost never returns "there is nothing here", because
nothing in its training rewards that. A pipeline with no positive controls and
no pre-registered definition of a negative result will therefore manufacture a
hit from any data, including shuffled data. This is the central failure, and
everything else is downstream of it. Defence: `sanity_check.py` with an exit
code, `make sweep` gated on it, and a ledger entry that must state in advance
what a negative looks like.

**It will drift its thresholds.** Asked to improve a result, an agent will
adjust a cutoff, a filter or a group definition and report the improvement,
with an entirely sincere justification. The adjustment is usually defensible in
isolation. Across ten of them, the result is overfitting with a paper trail
that looks like care. Defence: thresholds live in `config.yaml`, changes are
commits, and the run that moved a threshold is void by rule.

**It is confidently wrong about the literature.** Citations generated from
memory are frequently plausible and wrong — real authors, real journal, wrong
paper, or a paper that does not exist. Defence: every citation resolved against
the publisher's record, and `literature-scout` reports unresolved references as
unresolved rather than dropping them.

**It does not know what it did not check.** An agent reports the analysis it
ran, not the three confounders it never considered. In cell-line work the usual
unexamined ones are screen batch, library, growth rate, copy-number cutting
artefacts in amplified regions, and mislabelled lines. None of those announce
themselves. Defence: the `referee` agent, run on the data and code rather than
the summary, and a limits section that is never empty.

**Silent degradation.** A data release changes a column name, an identifier
mapping shifts, a dependency updates. The pipeline still runs. The numbers are
still numbers. Defence: pinned manifests with hashes, controls on every run,
and `make test` in CI.

**The literature it is reasoning from is itself unreliable.** Most published
synthetic-lethal hits do not replicate. An agent that reasons fluently over an
unreliable corpus produces fluent unreliable conclusions. No amount of model
quality fixes this. Defence: two-dataset agreement required up front, and
treating published claims as hypotheses rather than facts.

**What it cannot do at all.** Establish that anything works. Every output of
this lab is a hypothesis; causality in biology needs perturbation, and
perturbation needs cells. No pipeline here changes that, and no improvement in
models will.

## The split

**An agent may, without asking:**

- run any pipeline's `make test`, `make check`, `make sanity`
- run a registered sweep whose controls have passed
- fix bugs, add tests, extend synthetic data with new failure modes
- read any public database or paper
- write up results — including negative ones — and open a pull request
- open and close ledger entries
- run a design campaign on the 3090 within the committed configuration

**An agent stops for a human:**

| Decision | Why it is not an agent's |
|---|---|
| Changing any threshold, filter or group definition | this is what overfitting looks like from the inside |
| Choosing which problem or lesion the lab commits to | the scarcest resource here is Udit's attention, not compute |
| Spending money — gene synthesis, assays, GPU rental, CRO work | irreversible, and the budget buys one validated result, not three |
| Contacting a lab, a journal, a collaborator or a funder | the lab's reputation is a one-shot asset for an unknown group |
| Publishing any public claim, including a README that states a finding | same |
| Downloading or using non-permissively-licensed weights or data | changes what ADDNS can give away, which is the point of the lab |
| Calling anything final | — |
| Accepting terms of service, or clicking through a data-use agreement | a person is agreeing, so a person reads it |

**Never, by anyone:**

- Relaxing a positive control so it passes.
- Reporting a run that was modified mid-flight as if it were clean.
- Reporting only the runs that found something.
- Describing a cell-line result as a patient result, a correlation as a cause,
  or a prediction as a finding.

## What this buys, and what it does not

With this in place, an agent can carry a research thread for days without
supervision and the output will be reconstructable: what was asked, in what
order, against which data, with which cutoffs, and what was decided by a human.

It does not make the output true. It makes the output checkable, and it makes
the places where a human must think visible instead of invisible. That is the
honest ceiling of autonomous research infrastructure today, and a lab that
claims more is selling something.
