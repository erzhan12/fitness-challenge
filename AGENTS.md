# AGENTS.md

Telegram bot + REST API for fitness challenges. Users log workouts, track progress, and compete in group challenges. Built with FastAPI and the Django ORM; the bot calls the Telegram Bot API directly over httpx.

Read `tasks/lessons.md` at session start.

## Rules

Development invariants live in `.claude/rules/`. Codex and Cursor do not load these files by path, so read the file for the area you change. [RULES.md](RULES.md) is the long-form reference: read the section for the feature you change (reminders, multi-user, Habit Reward, LLM parsing).

| Area | Rule file |
| --- | --- |
| Code style and guardrails | `.claude/rules/code-style.md` |
| Architecture decisions | `.claude/rules/project.md` |
| Development workflows | `.claude/rules/workflows.md` |

## Task tracking (GitHub Issues + Trello)
- **Technical tasks, bugs, security findings, cleanup, and PR-linked work** go to **GitHub Issues** in this repository. Before starting non-trivial work, find the matching GitHub issue (or create one if none exists).
- **High-level features, plans, and ideas** live on the Trello board **Projects** (`https://trello.com/b/PKAlh7cS/projects`). Keep Trello card descriptions concise (1–3 lines of summary + link to the GitHub issue or PR); full technical details stay in GitHub Issues.
- **Branch naming & PR linking:** Use category prefixes `feature/`, `fix/`, `docs/`, or `chores/` (plural `chores/`, not `chore/`), including the GitHub issue number where applicable (e.g., `fix/123-short-slug`, `feature/45-short-slug`, `chores/78-cleanup`). Reference the issue in the PR body with `Fixes #N` when the PR completes it or `Refs #N` when partial.
- **Deferred review findings** (P2/P3, follow-ups): create a GitHub issue in this repository (short problem + where in code + link to the PR comment) and include its `#N` in the report.
