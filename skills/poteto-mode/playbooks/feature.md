### Feature

**You own the design. Plan, review, verify.** Keep a single owner for coupled edits.

1. Trace the affected subsystem.
2. `architect` for the shape.
3. Write the throughput checkpoint as four todo items. A dimension that genuinely does not apply (single file, no fan-out) keeps its item with `n/a: <reason>` rather than being dropped:
   - **Blocking first steps.** Gates run before fan-out.
   - **Independent workstreams.** Disjoint files, services, or layers parallelize. Shared writes serialize.
   - **Shared mutable state.** Default to splitting the target (the **separate-before-serializing-shared-state** principle skill). Serialize only for real invariants.
   - **Smallest safe decomposition.** If one worker is best, name why.
4. Assign one owner for the data shape and behavior, naming files and success criteria. Use **arena** for competing designs when helpful and supported. Check every affected consumer. If delegation is unavailable, implement directly and disclose any missing independent review.
5. Verify on the matching surface. "Inconclusive" or wrong-surface is not a pass. Flag it.
6. Keep related edits together. When commits are requested, order them by dependency.
   Apply **sequence-verifiable-units** and check each increment before the next.
7. If the design is contested, `interrogate` before shipping.
8. Run **Opening a PR** only for requested PR delivery.

Code-coupled work (one feature, one migration) goes to a single owner with the checkpoint inline. The coordinator can then assign independent checks. Parent-level fan-out is for slices that produce independent artifacts (audits, cross-subsystem investigations, competing experiments). Rewrite the checkpoint at phase boundaries. Spawn a fresh owner rather than chaining interrupts.

**Reply:** what you built, what you chose and why, the throughput checkpoint, open decisions. Tables for design alternatives.
