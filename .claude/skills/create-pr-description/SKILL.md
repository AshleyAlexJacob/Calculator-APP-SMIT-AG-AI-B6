---
name: create-pr-description
description: Analyzes git logs, commits, and branch name to draft a PR description in a fixed markdown format (Summary, Problem, Solution, Test plan). Use when the user asks for a PR description, pull request body, or invokes /create-pr-description.
---

# Create PR Description

Draft a pull request description by analyzing the branch, commit history, and diff. Output **only** the markdown body — no preamble, no "here's your PR description".

## Workflow

1. Run in parallel:
   - `git branch --show-current`
   - `git status`
   - `git log --oneline -20`
   - `git log main..HEAD --oneline` (or `master..HEAD` if that is the default base)
   - `git diff main...HEAD` (or `master...HEAD`; use the repo's actual base branch)

2. If the base branch is unclear, check `git remote show origin` or ask the user.

3. Read the diff and commits. Infer:
   - **Why** the change exists (Problem)
   - **What** changed at a behavioral level (Summary, Solution)
   - **How** to verify the specific changes (Test plan)

4. Use the branch name as a hint for intent (e.g. `fix/blacklist-cache-miss`, `feat/evaluate-hmac`) but prefer diff and commit evidence over naming alone.

5. Output the description using the template below. Fill every section; do not leave placeholders.

## Output template

Use this structure exactly:

```markdown
## Summary

[One short paragraph: what this PR does and the user/system impact.]

## Problem

[One short paragraph: what was broken, missing, or risky before this change.]

## Solution

- [Bullet: concrete change 1]
- [Bullet: concrete change 2]
- [Add bullets only for meaningful changes; skip noise like formatting-only edits unless that is the whole PR]

## Test plan

1. [Automated: specific test file, command, or CI check that covers this change]
2. [Automated: additional automated coverage if applicable]
3. [Manual: specific step to verify behavior in dev/staging]
4. [Manual: additional manual check if applicable]
```

## Section rules

### Summary
- 2–4 sentences max.
- Lead with outcome, not file names.
- Mention scope (API, service, script, docs) when relevant.

### Problem
- 2–4 sentences max.
- State the gap, bug, or requirement — not the implementation.
- Omit if commits/diff are purely additive with no prior defect; say what capability was missing instead.

### Solution
- Bullet points only (no sub-bullets unless necessary).
- One bullet per logical change: endpoint, rule, schema, migration, script, test, doc.
- Describe behavior ("Add JWT auth to blacklist manage routes") not paths ("Changed `blacklist.py`").

### Test plan
- **Numbered list** — manual and automated entries mixed, ordered by importance.
- Tie each item to **this PR's changes**, not generic project testing.
- Automated: name `pytest` paths, test modules, or `make`/`npm` targets when known; otherwise suggest the narrowest command (e.g. `pytest tests/api/test_blacklist_internal.py`).
- Manual: concrete steps with inputs/expected outcomes (e.g. "POST /evaluate with blacklisted MSISDN returns 403 and reason code X").
- Include at least one automated and one manual item when both are feasible.

## Quality checks

Before outputting, verify:
- [ ] Summary and Problem are each a single short paragraph
- [ ] Solution uses bullets only
- [ ] Test plan is numbered and references specific changes
- [ ] No secrets, tokens, or PII in the description
- [ ] No filler ("various updates", "misc fixes") — be specific

## Output format

Return **only** the filled markdown template (starting with `## Summary`). No wrapper text, no explanation outside the template.
