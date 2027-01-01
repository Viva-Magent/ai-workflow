### Authoring or modifying a skill

#### Admission

Apply these checks before adding a skill, adopting external guidance, or expanding a skill's responsibilities. Skip them for routine maintenance. Respect explicit user choices.

1. **Need.** For an existing capability, cite an observed failure or reproduce the gap. For a new capability, an explicit user request is enough. Defer speculative additions.
2. **Overlap.** Search existing skills, playbooks, and principles by behavior. Reuse what already works. Identify what would still change.
3. **Fit.** Prefer an executable check for a mechanical rule. Put task guidance in the relevant skill, sequencing in its playbook, and shared judgment in a principle. Add a standalone skill only for a distinct purpose, clear trigger, and independently useful result. Keep local invocation and authorization boundaries when adapting external material.
4. **Benefit.** Define the observable improvement and what should stay unchanged. Weigh extra questions, tool calls, and context against the benefit. Defer optional additions that impose recurring costs without demonstrated value.

#### Edit and verify

1. Use `$skill-creator` when available. Preserve existing invocation policy and keep task-specific guidance in the skill or its references.
2. Check that frontmatter has `name` and `description`, referenced files exist, and cross-skill links resolve.
3. Verify mechanical fixes directly. For behavior changes, try a representative task and an unrelated task that should stay unaffected. Use [Eval](./eval.md) when changing defaults or when the benefit is uncertain.
4. Run **Opening a PR** only for requested PR delivery.

Keep only prose that changes a decision. Explain a rule only when needed. Point to structural sources (types, READMEs, config) per the **encode-lessons-in-structure** principle skill. Delegate to other skills by path.

**Reply:** summarize the decision, evidence, and any unverified benefit.
