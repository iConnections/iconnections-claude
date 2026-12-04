---
name: roadshow
description: For fund managers. Plan a roadshow — find allocators in a city or region whose mandates fit the fund (or look like LPs the user already knows), draft personal outreach, and send it from the user's own mailbox or as iConnections messages. Use when a GP is travelling, planning a roadshow, or asks which LPs are in a city.
argument-hint: '<city or region> <dates>'
---

Fill a roadshow with the right allocators. Follow using-violet for every step.

1. **Trip.** From `$ARGUMENTS`: city or region and dates. Ask for anything missing. Ask which fund the trip is for if they have several.
2. **Their data.** Read known firms and statuses from their CRM or uploaded file, if they have one. Ask if they want lookalikes of LPs they already know; if yes, take those LPs from their data.
3. **Match.** Dispatch `lp-matcher` with the fund, the location scope, the lookalikes and exclusions. If agents are not available, do the same steps here.
4. **Pick.** Show the shortlist (location, fit, label from their data). The user picks.
5. **Draft.** Dispatch one `request-writer` per pick, occasion `roadshow` with the city and dates, at most 5 at a time. Review each: approve, edit or skip.
6. **Send, if they want.** Choose the channel per recipient:
   - **Email** from their connected mailbox: put each approved message in their Drafts (or send, if the tool sends and they confirm). List anyone without an email address.
   - **iConnections message** through Violet, using the batch rule in using-violet.
   Standalone meeting requests cannot be created through Violet; for those, give the text and the person's link.
7. **Offer once:** add the picks to a pipeline named for the trip, and export the list with dates for their calendar.
