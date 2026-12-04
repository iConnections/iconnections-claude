---
name: event-outreach
description: For fund managers. Plan and send meeting requests to allocators at an upcoming iConnections event — pick the right allocators (or the ones on the user's pipeline who are attending), draft one personal request each, review them, and send the approved ones. Use when a GP is preparing for an event, wants meetings at Global Alts or another event, or asks who to request.
argument-hint: '<event>'
---

Get the user meetings with the right allocators at an event. Follow using-violet for every step.

1. **Event.** Confirm the event in `$ARGUMENTS` with Violet (name, dates, city, whether the user is registered and whether it has a meetings programme). If several match, ask which. If the user is not registered, say so and stop.
2. **Fund facts.** Ask Violet for the fund(s) they are raising for. Show a short brief (strategy, size, two or three proof points, anything to avoid) and let the user correct it. Every request uses only this brief.
3. **Targets.** Ask where to start: allocators matched to the fund, the user's pipeline members attending (ask Violet for pipeline items registered for the event), or both. For matching, dispatch `lp-matcher` with the fund, the event and exclusions from their CRM or file. If agents are not available, do the same steps here.
4. **Pick.** Show the shortlist with fit reasons and existing meetings already excluded. The user drops, adds or reorders.
5. **Draft.** Dispatch one `request-writer` per chosen allocator, occasion `event`, at most 5 at a time.
6. **Review queue.** Show each draft with its "why this wording". For each: approve, edit (apply their edits, then show it again), or skip. Edited drafts need approval again.
7. **Send, if they want.** Ask them to confirm by count ("send these 12 requests"). Then follow the batch rule in using-violet: one Violet conversation per request, check the pending action's recipient and text, execute, next. Report sent, skipped and failed with reasons. If they cannot send through Claude, give them the approved texts and the links to send in the app.
8. **Offer once:** add everyone requested to a pipeline (e.g. "<event> outreach"), and come back before the event to see who accepted (the pipeline skill).
