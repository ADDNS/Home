# ADDNS

Agentic Drug Discovery & Neuro Science Society. An open, non-commercial research
lab working on neuroscience, drug discovery and the human genome with AI agents
and public data.

Website: [addns.in](http://addns.in)

## Where things stand

The first research pipeline is built and passes its tests on simulated data. It
has not been run on real data, and the lab has no scientific results yet. The
[research page](http://addns.in/research.html) tracks each problem.

## Run the first pipeline

You need Git, Make and Python 3.11 or later. After the install, the test runs
offline in seconds and needs no accounts.

```bash
git clone https://github.com/ADDNS/Home.git
cd Home
python -m venv .venv && source .venv/bin/activate
pip install pandas numpy scipy statsmodels pyyaml
cd lab/pipelines/dependency
make test
```

It creates a simulated CRISPR screen with known answers hidden in it and checks
that the pipeline finds them. To run it on real data, follow the
[pipeline README](lab/pipelines/dependency/README.md).

## What is in this repository

| Path | What it is |
|---|---|
| `index.html`, `charter.html`, `research.html`, `lab.html` | the website, plain HTML served by GitHub Pages from `main` |
| `CNAME` | connects the site to addns.in; removing it takes the domain offline |
| [`lab/`](lab/README.md) | the research infrastructure: pipelines, run ledger, environments |
| [`lab/STACK.md`](lab/STACK.md) | the models, data and tools we use, with their licences |
| [`lab/AUTONOMY.md`](lab/AUTONOMY.md) | what an agent may do alone and what a person decides |
| [`.claude/`](.claude) | the research agents and the procedure they follow |
| [`CLAUDE.md`](CLAUDE.md) | the rules for any agent working here |

## Start your own research

The [ADDNS harness](https://github.com/ADDNS/harness) is a separate repository with the tools to build your
own pipeline: a run ledger, data manifests and a gate that refuses a real run
until the positive controls pass.

## Contributing

Corrections, bug fixes and new tests are welcome as issues or pull requests.
Three rules matter most:

- A pipeline must recover a known result before anyone looks at its new ones.
- A changed threshold needs its own commit that explains why.
- Runs that find nothing are published like any other.

To join as a fellow, see [How to join ADDNS](http://addns.in/#how-to-join).
Fellows own 100% of their research.

## Licence

- Code, configuration and agent instructions: [Apache 2.0](LICENSE).
- Website text, documentation and research write-ups:
  [CC BY 4.0](LICENSE-docs). Credit ADDNS and link to this repository.

Fellows' research belongs to them and is not covered by these licences unless
they choose to publish it here. Third-party models and data keep their own
terms, listed in [`lab/STACK.md`](lab/STACK.md).
