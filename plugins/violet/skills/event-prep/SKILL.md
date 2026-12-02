---
name: event-prep
description: Prepare the user for an upcoming iConnections event with the sessions to attend, the people to meet, briefings on them, and meeting requests sent with approval. Use when the user mentions preparing for, planning or getting ready for an iConnections event, or asks who they should meet there.
argument-hint: '[event name] [what you want from the event]'
---

Prepare the user for the event in `$ARGUMENTS`. Follow the using-violet skill for every call.

1. **Plan.** Dispatch the `event-planner` agent with the event name and the user's goal. If it returns several candidate events, ask the user which one and dispatch again.
2. **Review.** Show the plan. Ask which of the "worth requesting" people the user wants to pursue and which confirmed meetings they want briefings for.
3. **Brief.** Dispatch one `meeting-briefer` agent per chosen counterpart, in parallel, at most five at a time. Pass each the counterpart, the event and the purpose. Present the briefings together, in meeting order where times are known.
4. **Request.** For each person the user wants to meet, ask Violet to send a meeting request for this event, with the note the user approved. Do one request per conversation. Each comes back as a pending action: show the recipient and the full message, get a yes for that request, then execute it. Never approve several from one answer unless the user has seen every message and approved them by name.

Finish with what was sent, what was declined, and what is still waiting on the other side.

If the user cannot make changes through Claude, stop after step 3 and list the people to request in the iConnections app.
