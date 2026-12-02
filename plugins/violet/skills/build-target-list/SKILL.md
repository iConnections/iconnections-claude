---
name: build-target-list
description: Build a ranked target list on iConnections, either allocators and prospects for a fund manager or service provider, or funds for an allocator's mandate, and optionally save it as a pipeline. Use when the user asks who they should target, wants allocators for a fund, wants funds for a mandate, or wants a shortlist for an event.
argument-hint: '[criteria, fund or mandate] [optional event]'
---

Build a target list from `$ARGUMENTS`. Follow the using-violet skill for every call.

1. **Route.** If you do not know the user's type, ask Violet.
   - Allocator: dispatch the `fund-screener` agent with the mandate or criteria.
   - Fund manager or service provider: dispatch the `prospect-finder` agent with the fund or offering and the criteria.
   Pass the event if the user named one. For clearly separate segments, such as two strategies or two regions, dispatch one agent per segment in parallel.
2. **Present.** Show the ranked list with the criteria actually applied and the gaps the agent reported. Do not pad a short list.
3. **Refine.** If the user changes the criteria, dispatch again with the full revised criteria, not a patch on the previous result.
4. **Save, if asked.** Ask Violet to create a pipeline with the chosen entries, or add them to one the user names. This comes back as a pending action: show the pipeline name and the entries, get a yes, then execute it.

Offer the natural next step once: briefings on the top few (the `meeting-briefer` agent) or meeting requests at an event (the event-prep skill).
