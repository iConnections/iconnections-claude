---
name: diligence
description: For allocators. Generate tailored due-diligence questions for a fund — specific to its strategy and to gaps in its iConnections profile and documents — or for every fund the user is meeting at an event. Use when an LP asks what to ask a manager, for DD questions, or to prepare for manager meetings.
argument-hint: '<fund or event>'
---

Give the allocator sharp questions for each manager. Follow using-violet for every step.

1. **Scope.** From `$ARGUMENTS`: one fund (confirm with Violet; ask if several match), or an event, in which case ask Violet for the user's confirmed meetings there and take the funds.
2. **Mandate.** Ask which mandate the fund would serve, if the user has several; Violet can list them.
3. **Questions.** Dispatch one `diligence-questioner` per fund, at most 5 at a time. Include anything the user uploaded about the fund (deck, DDQ, notes). If agents are not available, read `${CLAUDE_PLUGIN_ROOT}/agents/diligence-questioner.md` and follow its method and output here, one fund at a time.
4. **Present.** Per fund: the top three questions, then all questions by topic, each with its "why ask".
5. **Offer once:** save everything as one document (in meeting order for an event), and add the funds to a pipeline if they are not on one.
