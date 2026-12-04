---
name: roadshow
description: For fund managers. Plan a roadshow — find allocators in a city or region whose mandates fit the fund (or look like LPs the user already knows), draft personal outreach, and send it from the user's own mailbox or as iConnections messages. Use when a GP is travelling, planning a roadshow, or asks which LPs are in a city.
argument-hint: '<city or region> <dates>'
---

Fill a roadshow with the right allocators. Follow using-violet for every step.

1. **Trip.** From `$ARGUMENTS`: city or region and dates. Ask for anything missing. Ask which fund the trip is for if they have several.
2. **Their data.** Read known firms and statuses from their CRM or uploaded file, if they have one. Ask if they want lookalikes of LPs they already know; if yes, take those LPs from their data and tell the user those names will be sent to Violet to find similar allocators.
3. **Match.** Dispatch `lp-matcher` with the fund, the location scope, the lookalikes and exclusions. If agents are not available, read `${CLAUDE_PLUGIN_ROOT}/agents/lp-matcher.md` and follow its method and output here, for the fund.
4. **Pick.** Show the shortlist (location, fit, label from their data), what was excluded, and possible matches to decide. The user picks.
5. **Draft.** Ask for the sender's name and role if you do not have them. Dispatch one `request-writer` per pick, occasion `roadshow` with the city and dates, the channel for that recipient, and the sender's name and role, at most 5 at a time. If agents are not available, read `${CLAUDE_PLUGIN_ROOT}/agents/request-writer.md` and follow its method and output here, one allocator at a time. Review each: approve, edit or skip.
6. **Send, if they want.** Choose the channel per recipient:
   - **Email** from their connected mailbox: put each approved message in their Drafts (or send, if the tool sends and they confirm). Addresses come only from Violet rows or their own data; never guess one, and list anyone without an address.
   - **iConnections message** through Violet, using the batch rule in using-violet.
   Standalone meeting requests cannot be created through Violet; for those, give the text and the person's link.
7. **Offer once:** add the picks to a pipeline named for the trip, and export the list with dates for their calendar.
