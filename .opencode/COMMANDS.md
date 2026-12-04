# Command cheatsheet (.opencode/commands/)

> This file lives under `.opencode/`, not inside `commands/`.
> OpenCode registers **every `.md`** under `commands/` as a command, so a `README.md` there would turn into a `/README` command.

## Available commands

| Command   | File        | Agent      | Model            | Runs in      | Purpose                                          |
| --------- | ----------- | ---------- | ---------------- | ------------ | ------------------------------------------------ |
| `/hello`  | `hello.md`  | current    | current          | main session | Demo: replies with one fixed line built from `$1` |
| `/review` | `review.md` | `reviewer` | reviewer's model | child session | Read-only code review, by severity, with line numbers |

## Language versions

Both versions sit side by side in the same directory: `hello.md` and `hello.cn.md`. OpenCode registers every `.md` as a command, so the Chinese files show up as `/hello.cn` and `/review.cn` next to the English ones. Agents behave the same way and gain `reviewer.cn` / `quick-answer.cn`; skills are separated by directory name (`commit-style` / `commit-style-cn`).

## Which one to use

- Need the model to read code and judge it → `/review`
- Want to talk to the reviewer directly instead of through a command → `Ctrl+X A`, pick `reviewer` (`mode: all`, so it can be a primary session; `subagent: true` in `/review` still forces a child session)
- Just need one quick answer without polluting the main thread → have the main agent delegate to `quick-answer` (no slash command; it only exists as a subagent)

## Authoring rules

1. **The file name is the command name**; subdirectories become slashes: `commands/team/rev.md` → `/team/rev`
2. The body is the prompt template; `description`, `agent`, `model`, `subagent` live in frontmatter
3. Arguments: `$ARGUMENTS` (whole string) or `$1`/`$2` (whitespace-split, quotes group words)
4. When the template has no placeholder, a non-empty argument is appended after a blank line
5. Saved files take effect immediately, no restart needed

## Two pitfalls

**1. `agent` in a command also switches the model**

```
command model  >  command agent's model  >  current session model
```

Unlike switching agents by hand (which keeps the model), writing `agent: xxx` applies that agent's model to the current session too. Only set it when you really mean it.

Exception: commands with `subagent: true` run in a child session, so the parent's agent and model are untouched (`/review` is one of these).

**2. Shell blocks bypass the permission flow**

```
!`git diff`
```

runs when the command is expanded and does not go through the agent's tool permissions. **Never put `$ARGUMENTS` inside a shell block.**

## Making it global

To use a command in every project, move the file to:

```
~/.config/opencode/commands/
```

Load order: global < project < nearest project. Custom commands can override built-in commands with the same name.
