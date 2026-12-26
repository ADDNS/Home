.PHONY: help test check sanity sweep clean
LESION ?= SMARCA4_loss
DATA   ?= data

help:
	@echo "make test              offline end-to-end run on synthetic data (seconds)"
	@echo "make check             are the real inputs present, and where do they come from"
	@echo "make sanity            positive controls on the real data (required before sweep)"
	@echo "make sweep LESION=...  the real sweep; refuses to run until sanity passes"

# Offline. No downloads, no accounts. This is what CI runs and what a new
# contributor runs first.
test:
	python synthetic.py --out data/synthetic
	python sanity_check.py --data-dir data/synthetic --out-dir results/synthetic

check:
	python fetch.py --check --data-dir $(DATA)
	python harmonize.py --data-dir $(DATA)

sanity:
	python sanity_check.py --data-dir $(DATA) --out-dir results/sanity

# The gate: a sweep whose positive controls have not passed in this working
# tree is not run. Removing this dependency is a scientific decision, not a
# convenience, and it belongs in a commit with a reason.
sweep: sanity
	python sweep.py --lesion $(LESION) --data-dir $(DATA) --out-dir results/$(LESION)

clean:
	rm -rf results data/synthetic
