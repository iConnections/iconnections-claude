---
name: daily-brief
description: Produce the user's iConnections brief for today, covering meeting requests waiting on them, unread messages, upcoming events and new matches. Use when the user asks what needs their attention on iConnections, asks for a morning or daily summary, or wants to catch up after time away.
argument-hint: '[optional focus, e.g. an event name]'
---

Build a one-screen brief from Violet. Follow the using-violet skill for every call.

Ask these as separate `ask_violet` conversations, in parallel:

1. Meetings: requests the user has received and not answered, requests they sent that are still pending, and confirmed meetings in the next 14 days.
2. Messages: unread chats and who is waiting on a reply.
3. Events: events the user is registered for in the next 60 days, and whether anything is outstanding for them.
4. Matches, by user type. Ask Violet which type the user is as part of this message.
   - Allocator: their active mandates and any suggested funds they have not looked at.
   - Fund manager or service provider: which contacts in their pipelines are attending their next event.

If the user gave a focus in `$ARGUMENTS`, restrict every question to it.

## Output

Order by what needs a decision first:

- **Waiting on you**: unanswered meeting requests and unread messages, oldest first.
- **Coming up**: confirmed meetings and events, by date.
- **Worth a look**: matches from step 4.
- **Suggested next steps**: at most three, each one thing the user can say yes to, such as "reply to the two pending requests" or "prepare for the event" (the event-prep skill).

Leave out a section that is empty. Change nothing during the brief; if the user picks a next step that changes something, handle it under the using-violet skill's write rules.
