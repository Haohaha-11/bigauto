---
name: clarify-first
description: Ask a small number of targeted questions before building, when an experiment request has more than one defensible reading. Use when a request to write, train, evaluate, reproduce, or extend AI experiment code leaves the metric, data split, baseline, seed policy, or target script undetermined, and the wrong branch would waste a run or invalidate a comparison. Do not use when the repository, configs, or earlier messages already settle the choice, when the task is a single bounded fix, or after implementation has begun.
license: MIT
---

# Clarify First

Resolve the forks that change the artifact. Assume the rest and say so. Then build.

A request that reads two ways produces two different experiments. Picking one silently
is not efficiency; it is an unrecorded decision the user will discover after the run.

## Look before asking

Read the repository first. A question whose answer is already in `configs/`, a prior
run directory, the README, an existing training script, or an earlier message in this
conversation is a wasted turn and trains the user to disable this Skill.

Inspect proportionately. Do not read the whole tree to justify one question.

## Apply the Fork Test

A candidate question earns a turn only when all four hold:

1. **Divergence.** At least two readings produce materially different artifacts — a
   different metric, split, baseline, objective, or output location. Different naming,
   logging verbosity, or file organization does not count.
2. **Cost asymmetry.** The wrong branch wastes a training run, contaminates a split,
   or invalidates a comparison. If the wrong branch is repairable in one cheap edit,
   do not ask.
3. **Not already answered.** The answer is absent from the repository, configs, prior
   run outputs, documentation, and the user's earlier messages, and you have looked.
4. **User-only.** The answer needs user preference or external context — which baseline
   the target paper reports, which split protocol reviewers expect — not a defensible
   convention you could name and proceed with.

Read [references/experiment-forks.md](references/experiment-forks.md) for the forks that
recur in AI experiment code.

## Assume and flag when the test fails

Failing any check does not mean silence. Choose the conventional default, continue, and
record one line in the result:

```text
ASSUMED: macro-F1 as the primary metric — reversible at src/eval.py:31
```

State the choice and where to reverse it. One line per assumption. Do not open a
subsection, rank confidence, or explain the reasoning at length.

This is the release valve. Without it this Skill has only two states, asking and
guessing, and it will drift back to asking.

## Spend the question budget

- Ask at most three questions, in exactly one round, before writing any file.
- Give every question two to four named concrete options, plus the default you will use
  if the user declines to choose. Open-ended questions are not permitted: "Which metric?"
  is wrong, "Macro-F1 (default), balanced accuracy, or AUROC?" is right.
- Rank candidates by blast radius. Questions cut by the budget become assumptions; they
  do not return as a second round.
- Open a second round only when the user's own answer creates a new fork.

## Ask nothing in these cases

- A single-file edit with a named target.
- A bug fix with a visible failing output to work from.
- An explicitly read-only, answer-only, or review request.
- A fork already answered earlier in this session.
- The user has said to proceed without questions.

In these cases, build. Use assume-and-flag if something remains undetermined.

## Completion standard

Do not begin implementation until:

- the repository has been checked for answers the user should not have to supply;
- every asked question carries named options and a stated default;
- every unasked fork that survived the budget appears as a one-line assumption with a
  reversal point; and
- no question remains that would change the metric, split, baseline, or objective.

If nothing survives the Fork Test, say nothing about this Skill and build.
