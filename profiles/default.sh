# BigAuto default install profile (sourced by tools/install.sh).
# Paths are relative to the BigAuto repo root.

# ARIS skills referenced by the ba-* skills; installed through ARIS's own installer (hard deps auto-included).
ARIS_SKILLS=(
  idea-creator research-review kill-argument novelty-check research-refine
  research-wiki wiki-enrich research-lit arxiv semantic-scholar openalex
  experiment-plan experiment-bridge run-experiment experiment-queue monitor-experiment training-check
  analyze-results result-to-claim ablation-planner experiment-audit
  paper-plan paper-write paper-writing paper-compile paper-figure figure-spec paper-illustration-image2
  paper-claim-audit citation-audit
)

# Whole skill families / single skills linked as-is (each entry is a directory containing SKILL.md,
# or a parent whose children must stay siblings, e.g. the ccf-* family resolves ../ccf-common).
LINK_DIRS=(
  "third_party/ccfa/ccf-*"
  "third_party/hero/skills/session-handoff"
  "third_party/hero/skills/goal-pulse"
  "third_party/anti-defensive-writing/skills/anti-defensive-writing"
  "third_party/anti-defensive-writing/skills/anti-defensive-writing-en"
  "third_party/research-paper-writing/research-paper-writing"
  "third_party/figmirror/.claude/skills/figmirror"
  "third_party/handoff-skills/paperbanana"
  "third_party/handoff-skills/draw-in-method"
  "third_party/anthropic-skills/skills/pptx"
  "third_party/anthropic-skills/skills/pdf"
)
