### Pause safely

**You own a clean stop. Leave a checkpoint a cold-start agent can resume from.** This is explicit only. On "keep going", "going to bed, keep going", or "don't stop", do not pause.

1. Stop at a safe boundary. Finish the current atomic step or back out of it. Start nothing new, and cancel any nested subagents.
2. Avoid external side effects. Record any open PRs or running processes.
3. Record branch, HEAD, status and the scope of pending edits. Preserve existing changes. Make a scoped checkpoint commit only if authorized.
4. Capture intent, progress, evidence, open issues, paths and next steps. Link the decision trail if present. Use a project handoff file or an OS temporary file when allowed. Otherwise include the note in the reply.

**Reply:** where you are in the loop, what's on disk versus still in your head (paths, no diff dumps), the commits you made and whether the tree is clean, and the first action on resume. This is a pause, not a final report.
