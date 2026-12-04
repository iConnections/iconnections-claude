---
name: triage
description: For allocators. Go through incoming iConnections meeting requests and messages, grade each against the user's mandates (meet, hold or pass), show what needs a reply first, and draft accepts, holds, polite declines and cancellations, sending only what the user approves. Use when an LP asks what to reply to, which requests are worth it, to clear their inbox, or to decline or cancel meetings.
argument-hint: '[event]'
---

Help the allocator answer the right people and decline the rest politely. Follow using-violet for every step.

1. **Collect.** Ask Violet for pending meeting requests received (for the event in `$ARGUMENTS`, if given) and unread or unanswered messages. Ask Violet for the user's active mandates. If the user has a CRM or list of managers with prior decisions, read it.
2. **Grade.** Dispatch one `request-grader` per item with the mandates and any prior decisions, at most 5 at a time; past 25 items, offer to continue. If agents are not available, do the same steps here one item at a time.
3. **Present.** Needs a reply first, then grouped by meet, hold, pass. Each row: sender (linked), firm, fund, event, verdict, readout, the one missing item for holds.
4. **Decide.** The user confirms or changes each verdict. Nothing is decided for them.
5. **Draft.** Dispatch one `reply-drafter` per decision: `accept`, `hold` (asks for the one missing item), `decline`, or `cancel` for meetings they want out of. Channel: iConnections, or email from their mailbox if they prefer.
6. **Send, if they want.** Review each draft (approve, edit, skip), confirm the batch by count, then follow the batch rule in using-violet: accept or decline the meeting request through Violet with the note, or send the message. Email goes to their Drafts. Report sent, skipped and failed.
7. **Offer once:** add the funds they will meet or hold to a pipeline (e.g. "Evaluating"), and diligence questions for the meetings (the diligence skill).
