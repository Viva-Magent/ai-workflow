---
name: arena
description: "Spawn N parallel candidates at the same task, pick a base, graft the strongest parts of the losers into it. Use for $arena, 'arena this', 'throw it in the arena', or when one attempt at a non-trivial artifact would lock in the wrong shape."
---

# Arena

Plan the six phases and define the exit check before launching candidates.

## Phase A: Frame

Every candidate gets the same prompt, so the prompt is the contract.

1. State the artifact each candidate is producing.
2. Derive the rubric, 3-6 concrete gradeable criteria for what success looks like on *this* task. It is the picker's tool in Phase D. Candidates only see the task.
3. Use at least two independent attempts when available. Omit model and reasoning overrides unless the user requested supported settings. If independence is unavailable, offer a single local exploration and identify the missing comparison. Do not claim a cross-model comparison for same-model runs.
4. Keep each output in its own worktree or unique directory under the system temporary folder. For blind runs use neutral path names.

## Phase B: Fan out

Use `spawn_agent` with `agent_type="default"` for each independent attempt when permitted. Supply the same task and grounding, separate output paths and a request for a short rationale. Track IDs and collect results with `wait_agent`. Respect concurrency limits.

If a candidate produces no output, proceed with N-1 and note the dropout.

## Phase C: Cross-judge

When independent review is available, give a fresh read-only reviewer the rubric and anonymized artifacts. Ask for a score per criterion and a recommended base. Do not give the reviewer author identities or candidate conversations. If no reviewer is available, mark the review missing and grade locally.

## Phase D: Pick a base

Read every candidate end to end before picking. Score each against the rubric criterion by criterion, not on holistic feel, and compare with the cross-judge when Phase C ran one. Agreement on the base confirms the pick. Disagreement means one of you is biased or the rubric was ambiguous. Read both rationales before deciding.

Pick the base a future maintainer can extend most easily without breaking invariants. When two feel tied, prefer the cleaner boundary or smaller API, per the Laziness Protocol.

## Phase E: Graft

Walk each losing candidate once more for what is worth porting into the base, usually one or two things per candidate, not most of it. Fold each graft in by hand, per the **redesign-from-first-principles** principle skill, so the result stays coherent under one mental model. Don't paste mechanically.

If the candidates converge on one shape, that is strong agreement. Note it and ship the consensus shape. No graft is needed. If they wildly diverge, Phase A was under-specified. Reframe and re-run rather than averaging the divergence.

## Phase F: Verify

Verify the synthesized artifact like any other output, per the **prove-it-works** principle skill. If verification finds a problem the arena missed, either Phase A was wrong (re-frame and re-run) or a candidate caught it and you missed the graft (go back to Phase E). Don't paper over it.

## Outputs

One synthesized artifact, with a short synthesis note alongside naming the base and why, the cross-judge's verdict or that Phase C skipped the judge, each graft with its source candidate, what was rejected and why, any convergence or dropouts, and the verification result.
