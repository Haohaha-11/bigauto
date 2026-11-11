# Coverage examples

Paired cases showing the boundary between a coverage report that earns its place and one
that is padding. The requests are synthetic.

## 1. Silent reduction — the case this Skill exists for

**Request:** "Add the ablation: run the model without the attention module, without the
positional encoding, and without both, 3 seeds each, and put the results in a table."

**What happened:** All three arms ran, but with one seed, because three seeds each did not
fit the session.

**Bad report:**

> Done! I've added the ablation study with all three arms and generated the results table.

**Why it fails:** Every word is true and the reader still ends up with a wrong belief. The
seed count was a stated item, and it was reduced without a word. The table will be read as
a three-seed result.

**Good report:**

```text
3 of 4 items as specified.
CHANGED  3 seeds per arm — ran 1 seed per arm; 3 seeds exceeded the session time budget (configs/ablation.yaml:12)
```

**Boundary:** The reduction is the entire content of the report. The three arms that worked
are one aggregate line.

## 2. Unpointable claim — downgrade rather than assert

**Request item:** "Make sure the data loader is deterministic."

**What happened:** A seed was set for the sampler, but the loader also uses multiple worker
processes and no worker seeding was added.

**Bad report:**

```text
DONE  Deterministic data loader
```

**Why it fails:** There is no single place to point at that establishes determinism. The
claim rests on belief, not on an artifact.

**Good report:**

```text
CHANGED  Deterministic data loader — sampler seeded at src/data.py:57; worker processes are not seeded, so multi-worker runs still vary
```

**Boundary:** An item that cannot be pointed at is `CHANGED`. The pointer that does exist is
still given, and the gap is named.

## 3. Complete delivery — say almost nothing

**Request:** A four-item cleanup, all four delivered as specified, each pointable.

**Bad report:**

```text
4 of 4 items as specified.
DONE  Item 1 (src/a.py)
DONE  Item 2 (src/b.py)
DONE  Item 3 (src/c.py)
DONE  Item 4 (tests/test_c.py)
All requirements have been fully satisfied.
```

**Why it fails:** The itemization carries no information the result does not already carry.
This is the padding the Skill is meant to displace.

**Good report:** Nothing beyond the normal result.

**Boundary:** Silence is the correct output when nothing deviates. The aggregate line appears
only when there is at least one deviation to contrast it against.

## 4. Substitution — name what was used instead

**Request item:** "Compare against the numbers from the DGCNN paper."

**What happened:** The paper's split is not available in the repository, so the comparison
was made against a locally retrained DGCNN on this repository's split.

**Bad report:**

```text
DONE  DGCNN comparison added
```

**Why it fails:** A locally retrained baseline on a different split is a different claim than
a comparison against published numbers. The substitution changes what the table means.

**Good report:**

```text
CHANGED  Compare against published DGCNN numbers — the paper's split is not in the repo; compared against a locally retrained DGCNN on our split instead (src/baselines/dgcnn.py, runs/dgcnn_local/)
```

**Boundary:** Substitution is a deviation even when the substitute is defensible. The reader
decides whether it is acceptable; the report does not decide for them.

## 5. Do not re-verify to fill the ledger

**Request:** A six-item spec, completed.

**Wrong behavior:** Re-running the test suite, re-reading the full diff, and opening a review
pass so the coverage report can be written with confidence.

**Why it fails:** The ledger records what was written during the task. A fresh audit at
handoff is exactly the repeated-checking loop that motivated this Skill set.

**Right behavior:** Read `.agent/coverage.md`, apply the pointer rule, report the deviations.

## 6. Not a multi-part request

**Request:** "The learning rate in `train.py` should be 3e-4."

**Right behavior:** Make the change. No ledger, no coverage line, no report.

**Boundary:** One item is not a spec. Opening a ledger here produces ceremony around a
one-line edit.
