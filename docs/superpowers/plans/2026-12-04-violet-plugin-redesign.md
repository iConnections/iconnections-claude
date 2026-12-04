# Violet plugin redesign (cap intro) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the v0.2 skills and agents of the `violet` plugin with the cap-intro set from the design: 10 read-only agents and 13 skills, pipelines as the tracking layer, CRM/file stitching, email through the user's own connector, released as 0.3.0.

**Architecture:** Pure markdown plugin over the Violet MCP. `using-violet` is the single contract (reading, stitching, pipelines, write policy, writing rules, fallback) and is preloaded into every agent. Agents hold only Violet's two read tools and do one unit of work each; skills run in the main conversation, bring in the user's CRM/files/email, dispatch agents (max 5 at a time) and own every write. A stdlib Python check script pins the inventory and the safety rules.

**Tech Stack:** Claude Code plugin format (SKILL.md, agent .md, plugin.json, marketplace.json), Python 3 stdlib for `scripts/check_plugin.py`, `claude plugin validate`, `claude -p --plugin-dir` for smoke runs.

**Spec:** `docs/superpowers/specs/2026-12-04-violet-plugin-redesign-design.md` (approved 2026-12-04). Read it before any task; tables there are the source for each agent's inputs/outputs and each skill's flow.

## Global Constraints

- Plugin `violet`, displayName "Violet from iConnections", marketplace `iConnections`, version `0.3.0`. `.mcp.json` unchanged (`https://violet.iconnections.io/mcp`).
- Plugin tool names: `mcp__plugin_violet_violet__list_violet_agents`, `mcp__plugin_violet_violet__ask_violet`, `mcp__plugin_violet_violet__execute_violet_action`.
- Every agent frontmatter: `name` (= file stem), `description` ("Use this agent when…", persona named), `model: inherit`, `color`, `skills: [using-violet]`, `tools: mcp__plugin_violet_violet__list_violet_agents, mcp__plugin_violet_violet__ask_violet`. Nothing else. Agents never write and never mention `execute_violet_action` except to say they cannot call it.
- Every skill frontmatter: `name`, `description` (persona named, trigger phrases), `argument-hint` where it takes arguments. `using-violet` adds `user-invocable: false`.
- Writes only when the user asked or accepted an offer; each shown exactly and approved; batches per the spec's "Executing a batch" rule; email only through the user's connected mailbox (draft unless the tool really sends), never Violet's email.
- Parallel agents: max 5 at a time, in waves; offer to continue past 25 items.
- Pipelines: name ≤ 32 characters, ≤ 200 items per add, items land in the default column, skip duplicates, allocators need `investorPreferenceId`, `theirs only` rows cannot be added.
- Event request text: 25–70 words, asks for 30 minutes, no dates/times/slots, no em dashes, no exclamation points.
- Never mention AI/models/scores; banned phrases: "compelling investment opportunity", "long-term capital appreciation", "unique opportunity".
- No hooks, no new dependencies, no service-provider content.
- Branch `task/aczebiniak/icp-<n>` (lowercase key), Conventional Commits, no AI attribution trailers.

## Review Focus

1. **Violet not connected or host down** (today `violet.iconnections.io` returns 404): a skill must say so and stop, never answer from memory or invent names. Pinned by the headless smoke run in Task 8.
2. **Agent tool absent** (Claude desktop/Cowork may not run plugin agents): every skill that dispatches an agent must say to do the steps inline instead. Pinned by `check_fallback` in Task 1.
3. **Violet rewrites approved text in a pending action**: the batch must reject and re-ask once, then skip. Pinned by `check_contract` (phrases `args` + `reject`) in Task 1, content in Task 2.
4. **Rows that can't go on a pipeline** (allocator without `investorPreferenceId`, `theirs only`, over 200): listed, not silently dropped. Pinned by `check_contract` in Task 1, content in Task 2.
5. **Empty or ambiguous results** (event matches several, no new LPs, unknown fund name): report and ask, never broaden silently. Pinned by `check_contract` ("do not broaden") in Task 1, content in Task 2.

---

### Task 1: Ticket, branch, and the plugin check script

**Files:**
- Create: `scripts/check_plugin.py`

**Interfaces:**
- Produces: `python3 scripts/check_plugin.py` — prints one line per check (`PASS name` / `FAIL name: reason`), exits 1 if any fail. Constants `EXPECTED_SKILLS`, `EXPECTED_AGENTS`, `READ_TOOLS`. Later tasks run it and expect named checks to flip to PASS.

- [ ] **Step 1: Create the Jira ticket and branch**

Create an ICP Task "Rebuild the Violet plugin around cap intro (skills, agents, pipelines)" linking the spec; then `node ~/.claude/skills/git-pr-flow/scripts/new-branch.js --type task --key ICP-<n>`. Move the uncommitted spec and this plan onto the branch.

- [ ] **Step 2: Write `scripts/check_plugin.py` (stdlib only, frontmatter parsed by hand)**

```python
EXPECTED_SKILLS = {"using-violet", "new-lps", "event-outreach", "roadshow", "profile-review",
                   "fund-shortlist", "triage", "diligence", "meeting-briefs", "plan-my-day",
                   "follow-up", "pipeline", "combine"}
EXPECTED_AGENTS = {"lp-matcher", "fund-matcher", "pipeline-auditor", "request-writer", "reply-drafter",
                   "request-grader", "profile-reviewer", "diligence-questioner", "meeting-briefer", "day-planner"}
READ_TOOLS = ["mcp__plugin_violet_violet__list_violet_agents", "mcp__plugin_violet_violet__ask_violet"]
```

Checks (each a function, all run, names as listed):
- `check_inventory` — `plugins/violet/skills/*/SKILL.md` stems == `EXPECTED_SKILLS`; `plugins/violet/agents/*.md` stems == `EXPECTED_AGENTS`.
- `check_agent_frontmatter` — per agent: keys exactly `{name, description, model, color, skills, tools}`; `name` == stem; `model` == `inherit`; `skills` == `[using-violet]`; `tools` split on `,` == `READ_TOOLS`; description starts "Use this agent when".
- `check_agents_read_only` — no agent body contains `execute_violet_action` except in a line that also contains "cannot" or "never".
- `check_skill_frontmatter` — per skill: `name` == dir; non-empty `description`; `using-violet` has `user-invocable: false`; every other skill body contains `using-violet`.
- `check_agent_refs` — every backticked token in a skill body that ends in an `EXPECTED_AGENTS`-style name (regex `` `([a-z-]+)` `` intersected with names that look like agents: in `EXPECTED_AGENTS` or matching `-(matcher|writer|drafter|grader|reviewer|questioner|briefer|planner|auditor)$`) is in `EXPECTED_AGENTS`.
- `check_fallback` — every skill that references an agent contains the phrase "If agents are not available".
- `check_contract` — `using-violet/SKILL.md` contains each of: "investorPreferenceId", "theirs only", "200", "32 characters", "do not broaden", "args", "reject", "at most 5", "Drafts", "25–70 words", "30 minutes".
- `check_manifest` — `plugin.json` version == `0.3.0`; `.mcp.json` url == `https://violet.iconnections.io/mcp`; marketplace name == `iConnections`.

- [ ] **Step 3: Run it to verify it fails**

Run: `python3 scripts/check_plugin.py`
Expected: exit 1; FAIL for every check except `check_agents_read_only` and `check_agent_refs` (old v0.2 files still present; `check_skill_frontmatter` fails on `using-violet` lacking `user-invocable: false`).

- [ ] **Step 4: Commit**

```bash
git add scripts/check_plugin.py docs/superpowers
git commit -m "chore: add plugin check script and cap-intro design (ICP-<n>)"
```

---

### Task 2: Rewrite the `using-violet` contract

**Files:**
- Modify: `plugins/violet/skills/using-violet/SKILL.md` (full rewrite)

**Interfaces:**
- Produces: section headings every skill and agent refers to by name: `## Reading`, `## Combining with the user's data`, `## Pipelines`, `## Writing`, `## Writing rules`, `## Working in batches`, `## Inside an agent`, `## Not connected`, `## Errors`.

- [ ] **Step 1: Write the file**

Frontmatter: `name: using-violet`, `user-invocable: false`, description: rules for any iConnections cap-intro request (funds, allocators, mandates, events, meetings, messages, pipelines, profiles) and for combining Violet results with the user's CRM, files or mailbox; load before any other skill or agent in this plugin calls Violet.

Body, one section per heading above, content from the spec:
- **Reading** — keep v0.2's rules (Violet is the only iConnections source, one focused ask, ask for "the table" so rows come back in `attachedResults`, reuse `conversationId`, `list_violet_agents` once, `[truncated]` means narrow). Add: when a result is empty or an event/fund/person matches several, report it and ask; do not broaden.
- **Combining with the user's data** — the spec's Data stitching section: sources, matching order (email, then firm + person name, firm-only), never merge on a fuzzy name silently, labels `new` / `known` / `conflict` / `theirs only`, emails are sparse (business-card exchanges only), output table or CSV/XLSX on request. CRM is read-only unless the user explicitly asks.
- **Pipelines** — the spec's "Pipelines are where tracking lives": offer once at the end of a skill, existing pipeline by name or a new one (≤ 32 characters), exact list, ≤ 200 per call, ids by type, allocators without `investorPreferenceId` and `theirs only` rows listed as not added, duplicates skipped, items land in the default column (no tool moves them; link the board).
- **Writing** — the spec's Write policy: only when asked or after an accepted offer; which iConnections writes exist and which do not (standalone meeting requests, mandates, Violet email → hand over the draft + `platform_link`); email through the user's connected mailbox, put in Drafts unless the tool really sends, never Violet; show each item exactly; batch rule; before `execute_violet_action` check `args` (recipient, text) equal what was approved, else `reject` and re-ask once, then skip; report sent / skipped / failed with reasons; `ALREADY_DECIDED` / `STALE` handling from v0.2; no `execute_violet_action` available → hand over drafts.
- **Writing rules** — the spec's shared writing rules verbatim in substance, including "25–70 words", "30 minutes", no dates/times/slots, no em dashes or exclamation points, banned phrases, never mention AI.
- **Working in batches** — at most 5 agents at once, waves of 5, offer to continue past 25; "If agents are not available, do the same steps here one item at a time and keep the batch small."
- **Inside an agent** — agents read only; return any `pendingAction` unchanged under `Pending actions`; never call `execute_violet_action`; use only data in the brief plus Violet.
- **Not connected** — no Violet tools, or the server errors / returns not found: say Violet is unreachable, tell them to sign in via `/mcp` (`plugin:violet:violet`) or try later; never answer from memory.
- **Errors** — keep v0.2's `FORBIDDEN` / `NOT_FOUND` rules.

Keep it under ~150 lines.

- [ ] **Step 2: Run the check**

Run: `python3 scripts/check_plugin.py`
Expected: `PASS check_contract`.

- [ ] **Step 3: Commit**

```bash
git add plugins/violet/skills/using-violet/SKILL.md
git commit -m "feat: rewrite the using-violet contract for cap intro (ICP-<n>)"
```

---

### Task 3: Finder agents — `lp-matcher`, `fund-matcher`, `pipeline-auditor`

**Files:**
- Create: `plugins/violet/agents/lp-matcher.md`, `fund-matcher.md`, `pipeline-auditor.md`
- Delete: `plugins/violet/agents/prospect-finder.md`, `fund-screener.md`

**Interfaces:**
- Consumes: `using-violet` sections from Task 2.
- Produces: output sections the skills read — `lp-matcher`: `Criteria applied`, `Matches` (table: name+link, firm, type, region, fit reasons, evidence, already on pipeline / CRM label, `investorPreferenceId` if Violet gave one), `Gaps`, `Pending actions`. `fund-matcher`: same shape with fund columns + mandate matched + `fundId`. `pipeline-auditor`: `Summary by stage`, `Needs attention` (overdue follow-up, gone quiet, stage behind reality, CRM conflict, at next event), `Suggested moves`, `Gaps`.

- [ ] **Step 1: Write the three agents** — frontmatter per Global Constraints (colors: blue, green, cyan). Bodies: input contract from the spec's Agents table, a numbered method (resolve fund/mandate/pipeline via Violet; scope by event / `dateAdded` / `lastProfileUpdate` / location; one person per firm; exclude existing meetings/requests and anything the brief marks as passed; `pipeline-auditor` reads rows via `get_pipeline_items` fields `favoritePipelineStatus`, `meetingStatusName`, `followUpDate`, checks meetings/messages for each, "gone quiet" = no activity in 3 weeks unless the brief says otherwise), and the output sections above.

- [ ] **Step 2: Delete the two replaced agents**

- [ ] **Step 3: Run the check**

Run: `python3 scripts/check_plugin.py`
Expected: no FAIL from `check_agent_frontmatter` or `check_agents_read_only` naming these three files.

- [ ] **Step 4: Commit** — `feat: add lp-matcher, fund-matcher and pipeline-auditor agents (ICP-<n>)`

---

### Task 4: Writing agents — `request-writer`, `reply-drafter`

**Files:**
- Create: `plugins/violet/agents/request-writer.md`, `reply-drafter.md`
- Delete: `plugins/violet/agents/follow-up-drafter.md`

**Interfaces:**
- Produces: `request-writer` → `Message`, `Alternative opening`, `Why this wording`, `Confidence` (low/medium/high), `Missing` (facts it needed but lacked). `reply-drafter` → `Subject` (email only), `Draft`, `Placeholders` (bracketed items the user must fill), `Why this wording`.

- [ ] **Step 1: Write both agents** — colors yellow, magenta. `request-writer` occasions: `event` (rules from Global Constraints), `roadshow` (names city and dates, asks for a meeting, 35–90 words), `intro` (35–90 words). Uses only the fund brief + allocator facts in its brief and Violet; relevance conditional unless evidenced. `reply-drafter` decisions: accept, hold (ask for exactly one missing item), decline, cancel, follow-up (shorter than the original, one new point), answer to an LP reply. Drafts only; never sends.

- [ ] **Step 2: Delete `follow-up-drafter.md`**

- [ ] **Step 3: Run the check** — Expected: no FAIL naming these files.

- [ ] **Step 4: Commit** — `feat: add request-writer and reply-drafter agents (ICP-<n>)`

---

### Task 5: Judging and prep agents — `request-grader`, `profile-reviewer`, `diligence-questioner`, `meeting-briefer`, `day-planner`

**Files:**
- Create: `plugins/violet/agents/request-grader.md`, `profile-reviewer.md`, `diligence-questioner.md`, `day-planner.md`
- Modify: `plugins/violet/agents/meeting-briefer.md` (rewrite)
- Delete: `plugins/violet/agents/event-planner.md`

**Interfaces:**
- Produces: `request-grader` → `Verdict` (meet / hold / pass), `Mandate`, `Readout` (≤ 24 words), `Strengths`, `Watch-outs`, `Evidence`, `Needs reply` (yes/no), `fundId`/`investorPreferenceId` if known. `profile-reviewer` → `Summary`, `Strengths`, `Improvements` (table: area, priority high/medium/low, observation, recommendation, why it matters). `diligence-questioner` → questions grouped by topic, each tied to a strategy point or a profile/document gap. `meeting-briefer` → the spec's brief sections, allocator variant includes diligence questions. `day-planner` → timed schedule table (time, what, where, who, notes) + `Conflicts`.

- [ ] **Step 1: Write the five agents** — colors red, green, blue, purple, cyan. `request-grader` grades fit to mandate independently of meeting status; `day-planner` uses confirmed meetings, agenda, hotel and the user's preferences from the brief, leaves 15-minute buffers between meetings in different rooms and a lunch block unless told otherwise.

- [ ] **Step 2: Delete `event-planner.md`**

- [ ] **Step 3: Run the check**

Run: `python3 scripts/check_plugin.py`
Expected: `PASS check_agent_frontmatter`, `PASS check_agents_read_only`; agent half of `check_inventory` matches.

- [ ] **Step 4: Commit** — `feat: add grading, review and prep agents (ICP-<n>)`

---

### Task 6: Fund skills — `new-lps`, `event-outreach`, `roadshow`, `profile-review`

**Files:**
- Create: `plugins/violet/skills/{new-lps,event-outreach,roadshow,profile-review}/SKILL.md`
- Delete: `plugins/violet/skills/{build-target-list,event-prep,improve-profile}/`

**Interfaces:**
- Consumes: agents from Tasks 3–5 by name; `using-violet` sections by heading.

- [ ] **Step 1: Write the four skills** — flows and offered writes exactly as the spec's Skills table. Each: one line "Follow using-violet", numbered steps, where the user decides, which agent per item (waves of 5), the fallback sentence "If agents are not available, …", the pipeline offer (Pipelines section), and the write offers. `event-outreach` review queue: show each draft with approve / edit / skip, then a count confirmation, then the batch rule. `roadshow`: email or iConnections message only; standalone meeting requests → draft + link. `argument-hint`s: `[since date] [event]`, `<event>`, `<city or region> <dates>`, `[fund]`.

- [ ] **Step 2: Delete the three replaced skills**

- [ ] **Step 3: Run the check** — Expected: no FAIL naming these skills in `check_skill_frontmatter`, `check_agent_refs`, `check_fallback`.

- [ ] **Step 4: Commit** — `feat: add fund skills for cap intro (ICP-<n>)`

---

### Task 7: Allocator and shared skills — `fund-shortlist`, `triage`, `diligence`, `meeting-briefs`, `plan-my-day`, `follow-up`, `pipeline`, `combine`

**Files:**
- Create: `plugins/violet/skills/{fund-shortlist,triage,diligence,meeting-briefs,plan-my-day,follow-up,pipeline,combine}/SKILL.md`
- Delete: `plugins/violet/skills/{daily-brief,event-follow-up}/`

- [ ] **Step 1: Write the eight skills** — per the spec's Skills table. Specifics: `triage` lists needs-reply items first, groups meet / hold / pass, then `reply-drafter` per decision; accept/decline via Violet only on yes. `meeting-briefs` collects all briefs into one document in meeting order and offers to save it as a file. `plan-my-day` offers calendar export only if a calendar connector exists and the user asks. `follow-up` takes notes pasted, uploaded, or from a notes connector. `pipeline` runs `pipeline-auditor` per pipeline (all pipelines when none named, waves of 5) and lists suggested column moves with board links. `combine` uses only the Combining section, no agents.

- [ ] **Step 2: Delete the two replaced skills**

- [ ] **Step 3: Run the check**

Run: `python3 scripts/check_plugin.py`
Expected: all checks PASS except `check_manifest`.

- [ ] **Step 4: Commit** — `feat: add allocator and shared cap-intro skills (ICP-<n>)`

---

### Task 8: Package, validate, smoke-test, ship

**Files:**
- Modify: `plugins/violet/.claude-plugin/plugin.json` (version `0.3.0`; description: "Violet, the iConnections assistant, for capital introduction: find, reach, prepare for and track the right allocators or funds, at events and year-round, combined with your own CRM and files.")
- Modify: `.claude-plugin/marketplace.json` (plugin entry description = same)
- Modify: `plugins/violet/README.md` (rewrite)

- [ ] **Step 1: Rewrite the README** — logo line kept; one paragraph on what it is; install block unchanged; "For funds" and "For allocators" sections, each a table of skills by stage (Find / Reach / Prepare / Follow through / Track) with three example prompts; "Your data" (CRM/files are read, nothing written unless you ask); "Sending and changes" (asked-or-offered, email lands in your Drafts); Privacy line unchanged.

- [ ] **Step 2: Run all static checks**

```bash
python3 scripts/check_plugin.py
claude plugin validate . --strict
claude plugin validate ./plugins/violet --strict --profile directory
```
Expected: every check PASS; both validations "✔ Validation passed".

- [ ] **Step 3: Smoke-test preload, tools and the not-connected path**

```bash
claude --plugin-dir ./plugins/violet --model haiku -p 'Dispatch the violet:lp-matcher subagent with exactly: "Diagnostic, call no tools. List the ## headings of the Working-with-Violet contract in your context, then the exact names of your tools." Print its reply verbatim.'
claude --plugin-dir ./plugins/violet --model haiku -p '/violet:new-lps since 2026-11-01'
```
Expected: first prints the Task 2 headings and only the two `READ_TOOLS` (plus nothing else, or reports no tools because Violet is unauthenticated, which is acceptable). Second says Violet is not reachable / needs sign-in and names no allocators.

- [ ] **Step 4: Commit, local review, PR, merge**

Commit `feat: release violet 0.3.0 for cap intro (ICP-<n>)`; run `code-review high` on `git diff origin/main...HEAD` and fix legit findings; push; `gh pr create` (body: what, why, validation incl. what was not tested live: Violet host 404, desktop agent support); link in Conductor; `gh pr merge --auto --squash --delete-branch` (merges immediately in this repo); `claude plugin marketplace update iConnections && claude plugin update violet@iConnections`.
