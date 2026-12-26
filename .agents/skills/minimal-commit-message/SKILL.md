---
name: minimal-commit-message
description: Produces a single minimal commit message from git status and diff. Use when the user asks for a commit message, one-liner commit, or invokes /minimal-commit-message.
---

# Minimal Commit Message

Generate **one line only** — no body, no bullets, no quotes.

## Workflow

1. Run in parallel:
   - `git status`
   - `git diff` (staged + unstaged; use `git diff --staged` if only staged matters)
   - `git log --oneline -10` (match repo tone)
2. Read the diff. Identify the **single main intent** — what actually changed, not every file touched.
3. Output the message and nothing else unless the user asked for alternatives.

## Message rules

- **One line**, ≤72 characters when practical
- **Imperative mood**: "Add", "Fix", "Remove", "Wire", "Refactor" — not "Added" or "Adds"
- **Minimal**: drop filler ("update", "changes to", "various", "misc")
- **Specific**: name the feature, module, or behavior — not "fix stuff" or "WIP"
- **One concern**: if diffs mix unrelated work, say so and suggest splitting instead of one vague line

## Pick the right verb

| Change | Lead with |
|--------|-----------|
| New feature / endpoint / module | Add |
| Bug fix | Fix |
| Behavior change, no new surface | Update or Wire |
| Delete code / feature | Remove |
| Restructure, same behavior | Refactor |
| Tests only | Test |
| Docs only | Document |

## Examples

| Diff | Good | Bad |
|------|------|-----|
| New blacklist API + gate in evaluate | `Add blacklist gate and internal manage API` | `Update files and add some blacklist stuff` |
| Redis cache miss fallback fix | `Fix blacklist cache miss falling through to allow` | `Fixed bug` |
| HMAC test assertions only | `Fix evaluate HMAC contract tests` | `Changes` |

## Output format

Return exactly:

```
<commit message>
```

No preamble ("Here's your message:"), no markdown fencing around the line, no second line.
