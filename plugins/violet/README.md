<img src=".claude-plugin/icon.png" alt="iConnections logo" width="96">

# Violet from iConnections

Work with Violet, the iConnections assistant, from Claude. The plugin connects Claude to your iConnections account and adds workflows for fund managers, allocators and service providers: a daily brief, event preparation, post-event follow-up, target lists and profile upkeep.

Violet answers as you, with your access. Nothing is sent or changed on iConnections until you approve that specific action.

## Install

```
/plugin marketplace add iConnections/iconnections-claude
/plugin install violet@iconnections-claude
```

Then run `/mcp`, choose the Violet server (`plugin:violet:violet`) and sign in with your iConnections account. Your account must be enabled for Violet in Claude; contact your iConnections representative if sign-in succeeds but Violet reports no access.

## Use

Ask in plain language, or start a workflow directly:

| Command | What it does |
| --- | --- |
| `/violet:daily-brief` | Meeting requests waiting on you, unread messages, upcoming events, new matches |
| `/violet:event-prep <event>` | Sessions to attend, people to meet, briefings on them, meeting requests |
| `/violet:event-follow-up <event>` | Who to follow up with, a draft for each, sending the ones you approve |
| `/violet:build-target-list <criteria>` | Allocators for a fund, or funds for a mandate, ranked with reasons |
| `/violet:improve-profile` | Gaps in your profile or fund listing, and the edits you approve |

```
/violet:event-prep Global Alts Miami, I want to meet family offices allocating to private credit
```

The workflows hand research to five agents that can only read from Violet: `prospect-finder`, `fund-screener`, `event-planner`, `meeting-briefer` and `follow-up-drafter`. Claude also uses them on its own when a request fits, and runs several in parallel, for example one briefing per meeting.

## Sending and changing things

Meeting requests, messages, pipeline changes and profile edits each stop for your approval. Claude shows the recipient and the full text or the fields that change, and acts only after you say yes to that action. If your account cannot make changes through Claude, you get the draft to complete in the iConnections app.

## Privacy

Requests go to Violet at `violet-mcp.iconnections.io` under your sign-in and are handled under the [iConnections Privacy Policy](https://iconnections.io/legal/privacy-policy/).
