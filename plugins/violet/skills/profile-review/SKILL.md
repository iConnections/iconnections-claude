---
name: profile-review
description: For fund managers. Review a fund's iConnections profile like a fundraising adviser — what is missing, stale or weak, ranked by what allocators care about — and apply the changes the user approves. Use when a GP asks to review, check, improve or update their fund profile or listing.
argument-hint: '[fund]'
---

Make the user's fund profile work harder with allocators. Follow using-violet for every step.

1. **Fund.** From `$ARGUMENTS`, or ask Violet which funds the user can edit and ask which one.
2. **Review.** Dispatch `profile-reviewer` for the fund. If agents are not available, read `${CLAUDE_PLUGIN_ROOT}/agents/profile-reviewer.md` and follow its method and output here, for the fund. If the user uploaded a deck, DDQ or tear sheet, include what it says so the review can spot facts missing from the profile.
3. **Present.** Summary, strengths, then improvements in priority order. Keep it to one screen.
4. **Agree changes.** Go through the improvements the user wants. Facts (AUM, returns, terms, team) come from the user or their documents, never estimated. Rewrite descriptions only when asked.
5. **Apply, if they want.** Ask Violet to update the agreed fields, one section at a time. Show each field before and after, check the pending action matches, and execute only on yes. Then ask Violet for the updated profile and show what changed.
6. If they cannot make changes through Claude, give them the agreed values and the link to edit the profile in the app.
