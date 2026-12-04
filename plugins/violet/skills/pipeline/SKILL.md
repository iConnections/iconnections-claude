---
name: pipeline
description: For funds and allocators. Show where things stand in the user's iConnections pipelines — for a fund, where the raise stands; for an allocator, where each fund under evaluation stands — with overdue follow-ups, relationships gone quiet, entries whose stage is behind, CRM conflicts, and who is at the next event. Use when the user asks about their pipeline, where their raise stands, who to chase, or what needs attention.
argument-hint: '[pipeline name] [event]'
---

Tell the user where their relationships stand and what to do next. Follow using-violet for every step.

1. **Pipelines.** Ask Violet for the user's pipelines. Use the one named in `$ARGUMENTS`; if none is named, use all of them (pinned first); if a name matches several, ask.
2. **Their data.** If the user has a CRM or file with stages for these firms or people, read it to compare.
3. **Audit.** Dispatch one `pipeline-auditor` per pipeline, at most 5 at a time, with the next event if named and the CRM stages. If agents are not available, read `${CLAUDE_PLUGIN_ROOT}/agents/pipeline-auditor.md` and follow its method and output here, one pipeline at a time.
4. **Present.** For each pipeline: counts by stage, then what needs attention, most urgent first (waiting on the user, overdue follow-ups, gone quiet, stage behind, conflicts, at the next event).
5. **Suggested moves.** List entries that should move columns, with why and the board link. No tool moves them; the user moves them on the board.
6. **Offer once:** draft the follow-ups it suggests (the follow-up skill), request meetings with pipeline members at the event (the event-outreach skill), or add new matches to the pipeline.
