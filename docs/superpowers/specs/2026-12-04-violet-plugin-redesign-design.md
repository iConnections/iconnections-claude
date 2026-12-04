# Violet from iConnections: plugin redesign

Date: 2026-12-04 · Owner: Adrian C · Repo: `iConnections/iconnections-claude`, plugin `plugins/violet`

## Intent

iConnections is a capital-introduction business: **funds (GPs) and allocators (LPs) meet at iConnections events** and on the platform year-round. The first version of this plugin was built around generic jobs (daily brief, prospect lists, profile edits, service providers) and does not match that. This redesign rebuilds the plugin around what funds and allocators actually do around events, borrowing the agent and workflow design from Envoy (`iConnections/be-envoy`, `fe-envoy`) and the ideas the internal team collected.

**The plugin's job is to help users with capital introduction**: a fund finding, reaching and winning over the right allocators; an allocator finding, evaluating and responding to the right funds. At events and year-round.

How it does that: it pulls iConnections data through Violet, joins it with the user's own data (their CRM, uploaded files), and drafts what the user needs to send. It changes nothing on its own; writes happen when the user asks or accepts an offer.

The skills follow the cap intro cycle:

| Stage | Funds | Allocators |
| --- | --- | --- |
| Find | `new-lps`, `roadshow` | `fund-shortlist` |
| Reach / respond | `event-outreach`, `roadshow` | `triage` |
| Prepare | `profile-review`, `meeting-briefs`, `plan-my-day` | `diligence`, `meeting-briefs`, `plan-my-day` |
| Follow through | `follow-up` | `follow-up`, `triage` (declines, cancellations) |
| Track | `pipeline` | `pipeline` |
| Across all | `combine` | `combine` |

## Users

- **Funds / GPs.** Want meetings with the right allocators, before and at events, on roadshows, and as new LPs join. Burn time hunting lists in the dashboard ("no one wants to be in the dashboard"), writing request notes, and prepping for meetings.
- **Allocators / LPs.** Get many meeting requests and DMs. Want to see what fits their mandates, ask good diligence questions, and decline or cancel politely instead of ghosting.

Both use Claude desktop, Cowork or Claude Code. Service providers are out of scope.

## Goals

1. A small set of **agents** that do the repetitive per-item work (one per allocator, request, fund or meeting), in parallel, read-only.
2. **Skills** that run each workflow end to end in the main conversation, with the user deciding.
3. Every skill can **stitch Violet results with the user's own data**: whatever CRM they have connected, or a CSV/Excel they upload.
4. Outbound communication goes through **the user's own email connector**, never through Violet's email.
5. Packaged cleanly as one plugin, "Violet from iConnections", in the `iConnections` marketplace.

## Non-goals

- Service providers.
- Proactive alerts. A plugin only runs when the user asks; "tell me when new LPs match" needs a platform notification or a Claude scheduled task, outside this work.
- Writing meeting notes into iConnections profiles (the "Granola-style note taker"). No tool writes notes; needs a platform endpoint. The plugin can still *use* notes the user provides or a notes connector holds.
- Any scoring model. Envoy's fit and reply-probability models are not reachable; ranking is Claude's judgement over profiles and mandates.
- Copying Violet's server-side playbooks (Langfuse `skill-*` prompts) into the plugin. Violet keeps running them; copying would drift.
- Telemetry of user prompts from the client (no hooks). Server-side context on `ask_violet` is a separate platform-llm ticket.

## Anti-goals (failure even if it works)

- Anything written, sent or changed without the user asking or accepting an offer.
- A merged record built on a fuzzy name match the user never saw.
- A fact, number, fit claim or link that no Violet reply or user source contains.
- Messages that read like a mail-merge blast, or mention AI.

## Constraints

- **Violet only.** The only iConnections connection is the Violet MCP (`https://violet.iconnections.io/mcp`): `list_violet_agents`, `ask_violet`, `execute_violet_action`. Violet runs the platform tools (funds, allocators, contacts, events, agenda, attendees, meeting inbox, chats, mandates, pipelines, fund documents) inside its turn. Search tables come back as real rows in `attachedResults`, capped at 20,000 characters; platform searches return at most 50 rows per call. A Violet turn has about 120 s and 15 steps.
- **Agents can only hold Violet's read tools** (`list_violet_agents`, `ask_violet`). A plugin cannot know the tool names of a user's CRM or email connectors, and granting all tools would give agents send buttons with no way to ask the user.
- **Email connectors often only draft.** The Microsoft 365 connector has `outlook_create_draft`, no send. Treat "send" as "put it in their Drafts" unless the connected tool really sends.
- **Contact emails are sparse.** Pipeline and search rows carry no email; attendee and contact rows have one only where business cards were exchanged. Matching falls back to firm + person name, and email drafts list whose address is missing.
- **Pipelines can be read, created and added to, not moved.** Each pipeline row has its board column (`favoritePipelineStatus`), `meetingStatusName`, `followUpDate` and `platform_link`, and can be filtered to those registered for an event. There is no tool to move an item to another column or set a follow-up date; the plugin suggests moves and links to the board.
- **No tool lists a GP's roadshows.** `search_allocators` takes a roadshow UUID, but the plugin cannot discover it; roadshow targeting works from city/region and dates.
- **Event meeting requests have no subject field** — the request *message* is the subject line in practice. Standalone meetings have a title (max 80 chars).
- **Concurrency.** No Violet rate limit was found, but each turn is heavy. Cap parallel agents at 5 per batch everywhere (one rule in `using-violet`); larger batches run in waves of 5, and skills offer to continue past 25 items.
- **Where agents run is unverified.** Claude Code runs plugin agents. Whether Claude desktop chat and Cowork do is unknown. Every skill must still work if the agent tool is absent (see Fallback).

## Approaches considered

1. **Violet only — chosen.** One sign-in; covers inbox, meetings, chats and mandates, which the direct MCP lacks; returns real rows. Cost: each fetch is a full Violet turn, so bulk work is slower and Violet picks the filters. Revisit if testing shows bulk matching too slow or lossy.
2. Violet + direct iConnections MCP (`external-mcp`) for bulk reads. Faster, exact filters, but a second sign-in and permission model, and still needs Violet for inbox/meetings/mandates.
3. Migrate Violet's playbooks into the plugin. Only makes sense with approach 2; otherwise duplicates and drifts.

## Write policy

The plugin writes only in two cases: **the user asked** for that write, or **the plugin offered it and the user said yes**. Skills should offer writes the user would find useful at natural points (save a list, send the approved requests, put drafts in the mailbox), once, without nagging.

- **Where writes happen.** Only in the main conversation, never in an agent.
- **iConnections writes** go through `execute_violet_action` after Violet returns a pending action. On the external channel these exist: `send_event_meeting_request`, `update_meeting` (accept / decline / cancel / follow-up), `send_message` and `bulk_send_message` (platform chat), `create_pipeline` and `add_to_pipeline`, `update_profile`. Not available, because the channel strips their web-app cards: standalone meeting requests (`request_meeting`), creating or editing mandates (`emit_mandate_draft`), and Violet's email composer. For those, hand over the draft and the `platform_link`. Violet's own email is never used.
- **Email** goes through the user's connected mailbox (draft or send, per the connector).
- **CRM writes** only when the user explicitly asks (e.g. "add these to my HubSpot list"), through their CRM connector.
- **Approval.** Show each item exactly (recipient, full text, or before/after fields) and get a yes. For a batch, the review queue counts as per-item approval *only if* the user approved each item's exact text and then confirmed the batch by count ("send these 12").
- **Executing a batch.** Violet holds one pending action per conversation, so each item gets its own Violet conversation: ask Violet to send *exactly* the approved text, check the returned `args` (recipient and text) match what was approved, then `execute_violet_action`. On a mismatch, reject that one and re-ask once with the exact text; if it still differs, skip it and report. Run items one after another, not in parallel. Finish with sent / skipped / failed, with the reason for each failure (e.g. out of credits, already has a meeting, event started).
- If the user lacks write access (no `execute_violet_action`), hand over the drafts and point to the place in the iConnections app (`platform_link`).

## Pipelines are where tracking lives

Any relationship the user wants to track goes into an iConnections pipeline. The plugin does not keep its own list, and does not write tracking into the CRM unless asked.

- **Every skill that ends with relationships the user acted on or chose offers to add them to a pipeline**: matches from `new-lps`, `roadshow`, `fund-shortlist`; the allocators requested in `event-outreach`; funds an allocator marked meet or hold in `triage`; contacts followed up in `follow-up`; CRM or file rows matched in `combine`.
- **The offer**: an existing pipeline that fits (by name) or a new one with a proposed name (max 32 characters, e.g. "Miami 2027 outreach", "Credit funds evaluating"), plus the exact list. One yes covers that list. Max 200 items per call.
- **What can be added**: funds (by `fundId`), allocators (by `investorPreferenceId`; an allocator row without one cannot be added, say so), people (by `contactId`). Rows only in the user's own data (`theirs only`) cannot be added; list them.
- **Stage**: added items land in the board's default column, since no tool sets a column. Say so, and link the board.
- **Before adding**: check whether the item is already on that pipeline (or another) and skip duplicates.
- `pipeline` then tracks everything added this way.

## Data stitching

One shared procedure (in `using-violet`), used by every skill that touches outside data, and exposed directly as the `combine` skill.

- **Sources.** Violet results (rows with names, firms, ids, `platform_link`), the user's connected CRM (read-only by default), uploaded CSV/Excel/PDF, and notes the user provides or a notes connector holds.
- **Matching.** Email first; then normalized firm + person name; firm-only matches are firm-level. Never merge silently on a fuzzy name; list uncertain matches for the user to confirm.
- **Labels on every row.** `new` (on iConnections, not in their data), `known` (in both), `conflict` (e.g. CRM says passed, or a different stage), `theirs only` (in their data, not found on iConnections).
- **Use in workflows.** Agents receive the relevant extract in their brief (e.g. "exclude firms the CRM marks as passed; flag active prospects"). Agents never read CRM or files themselves.
- **Output.** A table in chat by default; a CSV/Excel file on request.

## Agents

All agents: `model: inherit`, `skills: [using-violet]`, `tools: list_violet_agents, ask_violet` (plugin-scoped names). Each takes one unit of work, returns a structured result, and never writes. Inputs beyond Violet arrive in the brief from the skill. Shared writing rules apply to every drafting agent (below).

| Agent | Persona | Input | Output |
| --- | --- | --- | --- |
| `lp-matcher` | Funds | Fund(s) + scope: event, `dateAdded` since, or city/region (roadshow); exclusions from user data | Ranked allocators, one person per firm, skipping existing meetings/requests: name + link, firm, type, region, fit reasons, evidence, any conflict with the user's data; "gaps" |
| `fund-matcher` | Allocators | Mandate(s) + scope: event or criteria; exclusions from user data | Ranked funds with fit to the named mandate, evidence from profile/documents, open questions |
| `request-writer` | Funds | One allocator + fund brief + occasion (event / roadshow / intro) | Request message (event: 25–70 words, asks for 30 minutes, no times), alternative opening line, rationale ("why this wording"), confidence |
| `profile-reviewer` | Funds | One fund profile (+ documents) | Adviser-style review: summary, strengths, improvements `{area, priority, observation, recommendation, whyItMatters}` |
| `request-grader` | Allocators | One incoming meeting request or DM + the allocator's mandates | `meet / hold / pass`, fit to which mandate, readout (≤24 words), strengths, watch-outs, evidence, needs-reply flag |
| `diligence-questioner` | Allocators | One fund (+ the mandate it would serve) | Questions grouped by topic, tied to the fund's strategy and to gaps in its profile/documents |
| `reply-drafter` | Both | One thread or meeting + a decision: accept, hold (ask for one missing item), decline, cancel, follow-up, or GP answer to an LP reply | Draft text + subject when for email; placeholders in brackets for anything unknown |
| `meeting-briefer` | Both | One counterpart (+ event, purpose, user notes) | Detailed brief: who, what they want/offer, history, fit, talking points, questions (for allocators: diligence questions inline), what was not found |
| `day-planner` | Both | Event + date + confirmed meetings + agenda + hotel + user preferences | Timed schedule with meetings, sessions, lunch, travel buffers, conflicts flagged |
| `pipeline-auditor` | Both | One pipeline (+ optional event, CRM extract) | Per item: board column, what actually happened (meetings, messages, CRM), and a flag: column behind reality (e.g. met but still "To contact"), follow-up date passed, gone quiet (no activity in N weeks), conflict with CRM, attending an upcoming event. Plus suggested moves and next step per item |

Removed from v0.2: `prospect-finder` (→ `lp-matcher`), `fund-screener` (→ `fund-matcher`), `event-planner` (→ `day-planner` + skills), `follow-up-drafter` (→ `reply-drafter`).

### Shared writing rules (from Envoy)

- Use only facts from Violet replies or the user's sources. No invented numbers.
- Never mention AI, models, scores or systems.
- Relevance stated conditionally unless there is evidence ("if X is in focus for you…"); no "your mandate" claims without a source.
- Ban generic filler ("compelling investment opportunity", "long-term capital appreciation", "unique opportunity").
- Event requests: no dates, times or slots (the platform schedules); "30 minutes" is the only length; no em dashes or exclamation points.
- Follow-ups shorter than the first note, one new point, never guilt-trip.
- Declines: polite, brief, no reason required unless the user gives one.

## Skills

Each is `/violet:<name>`, persona named in its description, 30–60 lines. Each lists the writes it may offer.

| Skill | Persona | Flow | Writes it may offer |
| --- | --- | --- | --- |
| `new-lps [since] [event]` | Funds | Allocators newly added (`dateAdded`) or with a recently updated mandate (`lastProfileUpdate`) that fit the user's funds, optionally only those at an event. `lp-matcher` per fund. Stitch with CRM and the user's pipelines (flag who is already on one) | Save as iConnections pipeline; add to a CRM list (if asked); export file |
| `event-outreach <event>` | Funds | Start from `lp-matcher`, or from "who on my pipeline is attending" → user drops names → one `request-writer` per allocator (parallel) → review queue (approve / edit / skip each) → confirm batch | Send event meeting requests via Violet; or email intros via their mailbox |
| `roadshow <city/region> <dates>` | Funds | `lp-matcher` by location, matching allocators whose mandates fit the GP's fund. If the user gives LPs they already know (CRM or file), also find lookalikes of those. → `request-writer` per allocator (occasion "roadshow": names the city and dates, asks for a meeting) → review queue | Email via their mailbox; iConnections message via Violet. Standalone meeting requests are not available through Violet: hand over the draft + `platform_link` |
| `profile-review [fund]` | Funds | `profile-reviewer` → agree changes with the user | Apply profile edits via Violet |
| `fund-shortlist [event]` | Allocators | `fund-matcher` per mandate → ranked funds at the event, stitched with CRM | Save as pipeline; export |
| `triage [event]` | Allocators | Pull pending requests + unread DMs → one `request-grader` each (parallel) → grouped meet / hold / pass with needs-reply first → user decides → `reply-drafter` per decision | Accept/decline/cancel in iConnections via Violet; replies via iConnections message or their mailbox |
| `diligence <fund or event>` | Allocators | `diligence-questioner` for one fund, or one per confirmed meeting at an event | Export as document |
| `meeting-briefs [event or date]` | Both | One `meeting-briefer` per meeting (parallel, ≤5 at a time), collected into **one document** in meeting order | Save the document (file / their drive) |
| `plan-my-day <event> [date]` | Both | `day-planner`, then adjust with the user | Export / add to their calendar (if they have a calendar connector and ask) |
| `follow-up [event]` | Both | Who to follow up with (Violet) + the user's notes (pasted, file, or notes connector) → `reply-drafter` per contact → user edits | Drafts/sends via their mailbox; iConnections messages via Violet |
| `pipeline [name] [event]` | Both | Funds: where the raise stands. Allocators: where each fund under evaluation stands. `pipeline-auditor` per pipeline (all pipelines if none named) → summary by stage, then what needs attention: overdue follow-ups, stale items, columns to move, who on the pipeline is at the next event | Add new matches to the pipeline; create a pipeline from a list. Column moves: list them with links (no tool) |
| `combine` | Both | Match any Violet result with their CRM or a file; labelled table | Export file |
| `using-violet` | (internal) | The contract: reading, stitching, writing, errors. Not in the slash menu (`user-invocable: false`) | — |

Removed from v0.2: `daily-brief`, `event-prep`, `event-follow-up`, `build-target-list`, `improve-profile`.

### Fallback when agents are unavailable

Each skill says: dispatch the named agent; if the agent tool is not available, do the same steps here, one item at a time, and keep the batch small (offer to continue).

## Idea coverage

| Internal idea | Covered by |
| --- | --- |
| Newly registered LPs matching fund profiles, before events or anytime | `new-lps` (+ `event` scope) |
| Roadshow → LPs in the area with similar mandates | `roadshow` |
| Meeting subject drafter | `request-writer` (in `event-outreach`, `roadshow`); also usable alone ("draft a request to X") |
| More detailed briefs, all in one place | `meeting-briefs` |
| Granola-style notes into profiles, then follow-ups | Partly: `follow-up` uses notes; writing notes to iConnections is out of scope |
| Fund profile reviews | `profile-review` |
| Day planner for event time | `plan-my-day` |
| LP diligence questions per strategy | `diligence` |
| LP declines / cancellations / follow-ups | `triage` + `reply-drafter` |
| Inbox AI: what's most interesting, where to reply | `triage` |
| "Actually tells them" | Out of scope (no proactive runs) |
| Track where things stand (pipelines) | `pipeline` + `pipeline-auditor`; every skill offers to add what the user wants to track to a pipeline |

## Packaging

- One plugin `violet`, display name "Violet from iConnections", marketplace `iConnections`. Version 0.3.0.
- README rewritten around the two personas: what each skill does, three example prompts each, how approvals and writes work, how CRM/file stitching works, privacy link.
- `marketplace.json` `renames` unchanged; removed skill and agent names need no rename entry.
- Validation: `claude plugin validate . --strict`, `claude plugin validate ./plugins/violet --strict --profile directory`.

## Left to the builder

- Exact wording of skills and agents, within the rules above.
- Agent colors, `maxTurns`, and whether a skill uses `argument-hint`.
- How each skill phrases its Violet questions, as long as each asks one focused thing and asks for the table.
- File format for exports (CSV vs XLSX) when the user doesn't say.

## Open items (to verify, not to decide)

- Whether Claude desktop chat / Cowork run plugin agents (decides how often the fallback runs).
- Which email connectors can send vs only draft.
- Whether the Violet host (`violet.iconnections.io`) is serving; currently 404 on every path (DEVOPS-5098).
