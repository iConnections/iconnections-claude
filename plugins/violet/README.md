<img src=".claude-plugin/icon.png" alt="iConnections logo" width="96">

# Violet from iConnections

Capital introduction in Claude. Violet, the iConnections assistant, helps funds find, reach, prepare for and track the right allocators, and helps allocators find, evaluate and answer the right funds, at iConnections events and year-round. It works with your own CRM and files too.

Violet answers as you, with your access. Nothing is sent or changed unless you ask for it or say yes when Violet offers.

## Install

```
/plugin marketplace add iConnections/iconnections-claude
/plugin install violet@iConnections
```

Then run `/mcp`, choose the Violet server (`plugin:violet:violet`) and sign in with your iConnections account. Your account must be enabled for Violet in Claude; contact your iConnections representative if sign-in succeeds but Violet reports no access.

## For funds

| Stage | Command | What it does |
| --- | --- | --- |
| Find | `/violet:new-lps [since] [event]` | Allocators new to iConnections, or with a fresh mandate, who fit your funds |
| Find, reach | `/violet:roadshow <city> <dates>` | Allocators in a city who fit your fund, with outreach from your own mailbox |
| Reach | `/violet:event-outreach <event>` | Who to request at an event, one personal request each, sent once you approve |
| Prepare | `/violet:profile-review [fund]` | Your fund profile reviewed like an adviser would, changes applied on your say-so |
| Prepare | `/violet:meeting-briefs [event]` | Detailed briefs on everyone you are meeting, in one document |
| Prepare | `/violet:plan-my-day <event>` | Your day at the event: meetings, sessions, lunch, travel |
| Follow through | `/violet:follow-up [event]` | Follow-ups from your meeting notes, sent from your mailbox |
| Track | `/violet:pipeline [name]` | Where your raise stands, who to chase, what to move |

Try: "Which new LPs fit Fund III and are going to Miami?", "Plan outreach for Global Alts New York", "I'm in London 12–14 May, who should I see?"

## For allocators

| Stage | Command | What it does |
| --- | --- | --- |
| Find | `/violet:fund-shortlist [event]` | Funds that fit your mandates, with evidence from their profiles and documents |
| Respond | `/violet:triage [event]` | Requests and messages graded against your mandates; accepts, holds, polite declines and cancellations drafted for you |
| Prepare | `/violet:diligence <fund or event>` | Due-diligence questions specific to each fund's strategy and gaps |
| Prepare | `/violet:meeting-briefs [event]` | Detailed briefs on every manager you are meeting, in one document |
| Prepare | `/violet:plan-my-day <event>` | Your day at the event |
| Follow through | `/violet:follow-up [event]` | Follow-ups after your meetings, so no manager is left waiting |
| Track | `/violet:pipeline [name]` | Where each fund you are evaluating stands |

Try: "Which funds at Miami fit my private credit mandate?", "What should I reply to this week?", "DD questions for the managers I'm meeting tomorrow"

## Your own data

`/violet:combine` matches any iConnections list with your CRM or a spreadsheet and labels each row new, already known, in conflict, or only in your data. The other commands use your CRM or files the same way when you have them. Your CRM and files are only read; nothing is written to them unless you ask.

Relationships you want to track go into your iConnections pipelines. Violet offers to add them at the end of each workflow.

## Sending and changes

- **Email** goes out from your own connected mailbox, usually as drafts for you to send.
- **iConnections** meeting requests, replies, messages, pipelines and profile edits are made only after you approve each one, or a batch you reviewed item by item.
- Standalone meeting requests and mandate edits are done in the iConnections app; Violet gives you the text and the link.

## Privacy

Requests go to Violet at `violet.iconnections.io` under your sign-in and are handled under the [iConnections Privacy Policy](https://iconnections.io/legal/privacy-policy/).
