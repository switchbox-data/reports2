---
name: linear-issue
description: >-
  Create or update a Linear issue for reports2 work: title format, What / Why /
  How / Deliverables, type, project, milestone, and status transitions. Use
  when the user asks for a ticket, issue or Linear update, says to turn the
  conversation into an issue, names a Linear identifier, or work starts or
  finishes on a tracked issue.
---

# Linear issues

All work is tracked in Linear issues, which sync to GitHub Issues. Create and update them with the Linear MCP tools; if those aren't available, say so and stop. Look up the team with `list_teams` rather than guessing, and search with `list_issues` for an existing issue before creating one.

Do not write issue bodies into the repo (not under `context/`, not under `.github/`).

## Fields

Every new issue has all of these before it is created:

- **Type**: **Code** (delivered via commits and PRs), **Research** (starts with a question; findings go in issue comments), or **Other** (proposals, graphics, coordination).
- **Title**: `[project_code] Verb phrase`, e.g. `[ny_aeba] Add winter peak analysis`. The project code matches `reports/<project_code>/`.
- **What**: high-level description; anyone can understand the scope at a glance.
- **Why**: context, importance, value.
- **How** (skip only when What is self-explanatory and the work is trivial): for Code, numbered implementation steps, trade-offs, dependencies; for Research, background, options to consider, evaluation criteria.
- **Deliverables**: concrete, verifiable outputs that define done: "PR that adds …", "Tests for …", "Comment in this issue documenting … with rationale and sources", "Google Doc at …". Never vague ("Finish the analysis") or unmeasurable ("Make it better").
- **Project**: must be set, matching `reports/<project_code>/`.
- **Status**: Backlog by default.
- **Milestone**: set when one applies (strongly encouraged).
- **Assignee**: set if known. **Priority**: set when urgency is clear.

Ask the user for any field you can't fill from the conversation; don't invent a project or assignee.

## Status transitions

Keep status current; the team relies on it.

| From         | To           | When                                                         |
| ------------ | ------------ | ------------------------------------------------------------ |
| Backlog      | To Do        | Picked for the current sprint                                |
| To Do        | In Progress  | Work has started (branch created, for Code issues)           |
| In Progress  | Under Review | PR ready for review, or findings documented                  |
| Under Review | Done         | PR merged (auto-closes), or the reviewer approves and closes |
