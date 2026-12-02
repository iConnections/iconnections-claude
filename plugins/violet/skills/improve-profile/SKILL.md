---
name: improve-profile
description: Review and improve the user's iConnections profile, whether a fund profile, an allocator's investment preferences, a contact profile or a service provider company profile, and apply the edits the user approves. Use when the user asks to review, complete, update or improve their iConnections profile or fund listing.
argument-hint: '[which profile or fund, and what to change]'
---

Work through the profile in `$ARGUMENTS` with Violet in a single conversation. Follow the using-violet skill for every call.

1. **Scope.** Ask Violet which profiles the user can edit: their contact profile, their investment preferences, their company, and which funds. If more than one could be meant, ask the user which.
2. **Review.** Ask Violet for the current profile and what is missing, outdated or weak. Present it as a short list of gaps, most valuable first.
3. **Propose.** For each gap the user wants to fix, agree the new value with them. Take facts such as AUM, terms, track record and team from the user or a document they provide. Never invent or estimate them. Improve wording only where the user asks for it.
4. **Apply.** Ask Violet to make the agreed changes, one profile section at a time. Each comes back as a pending action: show a before and after of every field in its `args`, get a yes for that set of changes, then execute it. If `args` contains a field the user did not agree to change, reject it and ask again.
5. **Confirm.** Ask Violet for the updated profile and show what changed.

If the user cannot make changes through Claude, stop after step 3 and give them the agreed values to enter in the iConnections app.
