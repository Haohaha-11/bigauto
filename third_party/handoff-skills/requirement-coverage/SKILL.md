---
name: requirement-coverage
description: Track every item of a multi-part experiment request and report at handoff which items were delivered, changed, or not done, each with a file, symbol, or run artifact as evidence. Use when a request carries three or more distinct items, arrives as a list or written spec, spans several turns, or when the user asks what was actually implemented. Do not use for single-item requests, and do not use it to re-run, re-test, or re-review work that is already finished.
license: MIT
---

# Requirement Coverage

The user believes every item landed. Report the ones that did not.

A partial delivery presented as a complete one is the failure this Skill exists to prevent.
The cost of that failure is paid later, by someone reading a results table built on an item
that was quietly dropped.

## Activate on multi-part work only

Open a ledger when the request carries three or more distinct actionable items, arrives as
a list or written specification, or accumulates across several turns.

A single-verb request gets no ledger. Do not open one for "fix this test" or "change the
learning rate."

## Build the ledger privately

At intake, record one row per item:

- the item, in the user's own terms;
- what would make it done;
- the status, initially `NOT DONE`;
- the evidence pointer, initially empty.

Write the ledger to `.agent/coverage.md` in the working directory, or to the path the user
names. The file is working memory, not a deliverable. Do not print it unless the user asks.

Persisting it is what makes handoff a cheap re-read instead of a memory test at the end of
a long session. Update rows as work completes; do not rebuild the ledger from recollection.

## Use three statuses

- `DONE` — delivered as the user specified it.
- `CHANGED` — delivered differently: reduced, substituted, partially covered, or deferred.
- `NOT DONE` — not delivered.

Do not add further statuses. A finer enum invites classification debate and spends tokens on
label selection instead of on the deviation itself. The difference between deferred and
abandoned belongs in the reason clause.

## Require an evidence pointer

An item cannot be marked `DONE` without a file path, symbol, test name, or run artifact that
shows it. **An item you cannot point to is `CHANGED`, not `DONE`.**

This rule is the anti-hallucination device. Believing an item landed and being able to point
at it are different things, and only the second one survives handoff.

Point at what exists. Do not run, re-run, or re-test anything to produce a pointer.

## Report only deviations

At handoff:

1. Give one aggregate line for the items delivered as specified — `6 of 9 items as specified`.
   Never itemize them. A green checklist of things that went fine is padding.
2. List every `CHANGED` and `NOT DONE` item: one line each, with the status, the reason, and
   the pointer where one exists.
3. Stop.

```text
6 of 9 items as specified.
CHANGED  Ablation over 3 seeds — ran 1 seed; 3 seeds exceeded the session budget (src/run_ablation.py:44)
NOT DONE Compare against the published DGCNN numbers — the paper's split is not in the repo
```

Do not add rationale prose, a next-steps section, a confidence score, or a change diary.
One line per deviating item and its pointer.

## Stay silent when nothing deviates

If every item is `DONE` with a pointer, emit nothing beyond the normal result. A report that
says everything went fine is the bureaucratic output this Skill is meant to displace.

## Never re-verify

Check the ledger against what was written during the task. Do not re-run tests, re-read the
diff, or open a fresh review pass to produce the coverage report.

Manufacturing an audit loop at handoff recreates the repeated-checking behavior this Skill's
users are trying to escape.

## Completion standard

Do not close the task until:

- every ledger row carries a status;
- every `DONE` row carries a pointer, and every unpointable row has been downgraded;
- every `CHANGED` and `NOT DONE` row carries a one-line reason; and
- the report contains the aggregate line and the deviations, and nothing else.
