# AGENTS.md

Telegram bot + REST API for fitness challenges. Users log workouts, track progress, and compete in group challenges. Built with FastAPI, Supabase, and python-telegram-bot.

Read `tasks/lessons.md` at session start.

## Rules

Development invariants live in `.claude/rules/`. [RULES.md](RULES.md) is the index. Codex and Cursor do not load these files by path, so read the file for the area you change:

| Area | Rule file |
| --- | --- |
| Code style and guardrails | `.claude/rules/code-style.md` |
| Architecture decisions | `.claude/rules/project.md` |
| Development workflows | `.claude/rules/workflows.md` |

## Linear (team YER)

- Before starting work, find the matching Linear issue (Linear MCP); if none exists for non-trivial work, create one in this repository's Linear project.
- Branch name = the issue's `gitBranchName` (contains `yer-NNN`), or put `YER-NNN` in the branch name; put `YER-NNN` in the PR title. PR body: `Fixes YER-NNN` when the PR finishes it, `Refs YER-NNN` when partial.
- Review findings deferred instead of fixed (P2/P3, "only in the list", follow-ups): create a Linear issue in the same project (Backlog, short problem + where in code + link to the PR comment) and name its key in the report.
