---
name: commit-style
description: Commit message convention for this lab repository
---

# Commit message convention

Follow these rules whenever you write a commit message in this repository.

1. Subject line: `type(scope): summary`, imperative mood, no trailing period, at most 72 characters.
2. Allowed types: `feat`, `fix`, `docs`, `refactor`, `test`, `chore`.
3. Body: explain why the change was made instead of restating what the diff already shows.
4. Do not mention the assistant, prompts, or the tools used.
5. Write the description in Simplified Chinese.

Example:

```
fix(parser): handle empty payloads

The old code assumed at least one field would be present. An empty payload now
returns an empty result instead of throwing.
```
