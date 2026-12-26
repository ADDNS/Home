---
name: research-run
description: Use whenever starting, running or reporting any ADDNS research run — an analysis sweep, a design campaign, a literature assessment. Covers pre-registration, the run itself, the referee pass and the ledger entry.
---

# How a research run works at ADDNS

A run that is not in the ledger did not happen. A result from an unregistered
run is not reportable. This is not bureaucracy — it is the only defence against
the specific way agent-driven research goes wrong, which is that many questions
get asked, the good-looking answers get kept, and nobody can reconstruct how
many were asked.

## 1. Register before you run

```bash
python lab/orchestration/ledger.py new --title "<short>" --question "<what you are asking>"
```

Fill in the whole "Registered before the run" section before executing anything.
The section that matters most is **what a negative result looks like**. If you
cannot say in advance what outcome would make you drop the idea, you do not yet
have a question, and running the pipeline will produce something that looks like
an answer regardless.

Fix in the entry, before the run: the data release, the thresholds (by pointing
at the config file and commit — never retyped), the positive controls, and how
many tests the run will perform.

## 2. Controls, then the run

Run the pipeline's positive controls first. If a control fails, the run is
**void**. Do not look at the novel output of a run whose controls failed; once
you have seen it you cannot unsee it, and you will find a reason the control
"doesn't apply here".

Never change a threshold, a filter or a group definition mid-run. If something
must change, the run is abandoned, the entry is closed as void with the reason,
and a new entry is registered. An entry is never edited to match what happened.

## 3. Close the entry whatever the outcome

Including, especially, "nothing passed the filters". Negative runs are committed
and written up the same way as positive ones. A ledger where every entry found
something is evidence of a broken process, not a productive lab.

Record every point where a human decided something, with the date.

## 4. Referee before anything leaves

Hand the result and the code — not your interpretation — to the `referee`
agent. Paste its verdict and reasoning into the entry. A result that has not
been refereed does not go into a draft, a README, an email to a lab, or a public
claim.

## 5. Limits section is never empty

State what the run cannot establish. For cell-line work that always includes:
this is a dish, not a body, and nothing here shows the dependency is causal in a
patient.
