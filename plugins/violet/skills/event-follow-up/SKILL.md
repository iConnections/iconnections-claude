---
name: event-follow-up
description: Follow up after an iConnections event by listing who to contact, drafting a message for each, and sending the ones the user approves. Use when the user asks to follow up after an event, to thank the people they met, or to chase meetings that did not happen.
argument-hint: '[event name] [tone or offer to include]'
---

Run post-event follow-up for the event in `$ARGUMENTS`. Follow the using-violet skill for every call.

1. **Draft.** Dispatch the `follow-up-drafter` agent with the event name and any guidance on tone or what to offer.
2. **Edit.** Show the list and drafts in priority order. Let the user edit, skip or reorder. Apply their edits to the text yourself.
3. **Send.** For each draft the user wants sent, ask Violet to send that exact text to that contact, one contact per conversation. Each comes back as a pending action. Check that the recipient and message in its `args` match what the user approved, show them, get a yes for that message, then execute it. If the text Violet proposes differs from the approved draft, reject it and ask again with the exact text.
4. **Report.** Sent, skipped, failed, and anything Violet could not send, such as a daily message limit being reached.

If the user cannot make changes through Claude, stop after step 2 and hand over the final drafts to send from the iConnections app.
