# Experiment forks

The forks below recur in AI experiment code and are the ones most often settled silently.
Each entry gives the fork, why the wrong branch is expensive, and the default to use under
assume-and-flag when the Fork Test does not earn a question.

These are examples, not a checklist to walk end to end. Most requests contain none of them.

## Evaluation metric and its direction

**Fork:** Macro-F1, micro-F1, balanced accuracy, AUROC, AUPRC, top-1 versus top-5.
Under class imbalance these disagree, and some rank models in opposite orders.

**Cost:** A table built on the wrong metric is not repairable by editing a caption. Every
number must be recomputed, and the conclusion may reverse.

**Default:** Match the metric already used by the repository's existing eval code or the
paper being compared against. Absent both, use macro-F1 for imbalanced classification and
accuracy for balanced classification.

Also settle whether higher is better for the selection criterion; a checkpoint selector
with an inverted comparison silently returns the worst model.

## Split protocol and the leakage boundary

**Fork:** Where the validation set comes from, whether the test set is touched at all,
whether splitting is random, grouped, or temporal.

**Cost:** A leaked split invalidates every number produced afterwards, and the failure is
invisible — results look better, not broken.

**Default:** Reuse the repository's existing split artifact if one exists. Never resplit a
dataset that ships with an official split. Never fit normalization statistics, vocabulary,
feature selection, or resampling on anything but the training partition.

Ask when records share a grouping key — patient, subject, session, document, site — because
random splitting leaks across the group and the correct choice is not inferable from code.

## Baseline identity, and whether to re-run it

**Fork:** Compare against numbers published in a paper, or re-run the baseline under this
repository's conditions.

**Cost:** Published numbers come from a different preprocessing pipeline, split, and compute
budget. Mixing them with locally produced numbers in one table produces a comparison that a
reviewer will reject.

**Default:** Re-run the baseline under identical conditions when its code is available.
Otherwise cite the published number and label it as cited in the table.

## Seed policy and variance reporting

**Fork:** One seed, or several seeds with a reported spread.

**Cost:** A single-seed difference smaller than seed variance supports no claim. Discovering
this after the fact means re-running everything.

**Default:** Set and log the seed for every run. Use three seeds and report mean with
standard deviation when the request compares methods; use one seed when the request is a
smoke test, a debugging run, or an implementation check.

## Compute budget parity across arms

**Fork:** Whether the proposed method and the baseline get the same epochs, steps, early
stopping rule, and hyperparameter search effort.

**Cost:** An unmatched budget makes the comparison meaningless, and the imbalance is easy to
introduce without noticing when one arm reuses a tuned config and the other does not.

**Default:** Match epochs, early-stopping criterion, and search budget across arms. State
the budget in the result when arms differ for an unavoidable reason.

## Modify the existing script, or create a new one

**Fork:** Edit `train.py` in place, or add `train_variant.py` beside it.

**Cost:** Editing in place can silently invalidate results already produced by that script
and break a colleague's in-flight run. Creating a new file can fork the codebase into two
drifting copies.

**Default:** Ask when prior run outputs exist that were produced by the script. Otherwise
edit in place and keep the change reversible.

This fork is high frequency in research repositories and is almost never stated by the user.

## Output location for results and checkpoints

**Fork:** Overwrite the existing run directory, or write to a new one.

**Cost:** Overwriting destroys results that may not be reproducible if the environment or
data has since changed.

**Default:** Write to a new timestamped or named run directory. Never overwrite an existing
one without an explicit instruction.

## Not forks

Do not spend the budget on these. Pick and proceed.

- Variable, function, and file naming.
- Logging verbosity, progress bars, and console formatting.
- Whether to add type hints or docstrings.
- Directory organization within a module.
- Batch size when it does not change the objective and memory allows the default.

These have no divergent artifact, and asking about them is what makes a clarifying Skill
worth disabling.
