# CLAUDE.md - Operational Reference

This file defines HOW to work in this project. WHAT to do is in SESSION_STATE.md. Any new Claude Code session must read both files before doing anything.

## PROJECT OVERVIEW

Telegram bot for small businesses built with python-telegram-bot v21 and SQLite. The stack includes Python 3.9+, python-telegram-bot v21, SQLite, python-dotenv, and APScheduler. Currently at git tag v0.1-stable, with Phase 1 closed and 6 critical bugs resolved.

## ENVIRONMENT SETUP

To activate the virtual environment: source .venv/Scripts/activate (in Git Bash).
To install dependencies: pip install -r requirements.txt.
Python version: 3.14.5 (any version >= 3.9 is acceptable).
Note: PYTHONIOENCODING=utf-8 is required for Windows (see lesson L11).

## PROJECT STRUCTURE

Tracked files at v0.1-stable:
- .gitignore - secrets and artifacts exclusions
- SESSION_STATE.md - project source of truth (read first)
- bot.py - main entry point, handler registration, error handler
- config.py - environment loading and BOT_TOKEN validation
- handlers/start.py - /start, /help, /contacto handlers
- handlers/faq.py - /faq command and callback handler with regex validation
- handlers/tickets.py - /ticket and /estado handlers with Markdown escaping
- handlers/admin.py - /admin and /cerrar handlers (admin-only)

Not tracked yet (will be added in Phase 3 when modified):
- database.py, faqs.json, handlers/__init__.py, .env.example, README.md, requirements.txt

Scripts phase1_b*.sh and phase2_*.sh are local tooling (not tracked in git).

## OPERATIONAL RULES (HARD RULES)

1. Do not assume anything about the project until you see it
2. Do not propose diffs without evidence
3. Prompts in plain text without markdown when they include commands
4. Pure ASCII in .md files edited by Claude Code
5. One change per commit. Conventional commits: fix(BXX):, feat(BXX):, etc
6. Tag at end of each phase: vX.Y-stable
7. Hypothesis failed twice is forbidden without new evidence
8. 3-layer validation: py_compile, import, real evidence
9. Byte-level verification when in doubt
10. User pastes raw evidence. Do not trust Claude Code verbal reports
11. Lessons learned documented live in SESSION_STATE.md
12. Senior false alarms acknowledged with "withdraw the alert"

## 3-LAYER VALIDATION

Layer 1: Run python -m py_compile <file> to check syntax.
Layer 2: Run python -c "import <module>" with BOT_TOKEN set in environment to check imports.
Layer 3: Gather real evidence via Telegram client test or pytest mock (in Phase 4+).
Note: Do not mix layers - run them in strict order.

## COMMIT CONVENTION

Format: <type>(BXX): <description>
Types: fix, feat, refactor, docs, chore, test
One change per commit (no mixing unrelated fixes).
Include a multi-line body explaining why and what was validated.

## PHASE WORKFLOW

Each phase has a clear entry and exit criterion.
Tag the repository at the end of each phase (e.g., v0.0-baseline, v0.1-stable).
SESSION_STATE.md is the source of truth for the current phase.
Read SESSION_STATE.md first, then update it after each commit.

## MODEL ROUTING (3 slots)

opus (main) -> Minimax M2.7: for planning and long reasoning tasks
sonnet (subagent) -> Nemotron: for mechanical edits and validation
haiku -> GLM-5.1: for mechanical fixes (experimental)
Reference: see AGENTS.md for the full routing policy.

## KEY LESSONS (pointer)

See SESSION_STATE.md for the full lessons list.
The four most critical lessons are:
- L01: All Claude Code prompts and editable .md files must be in English. README.md may remain in Spanish as human-facing file.
- L09: Phase 0 environment setup must include dependency verification, not just git init + .gitignore + SESSION_STATE.md.
- L11: Python on Windows uses cp1252 as default stdout encoding. Set PYTHONIOENCODING=utf-8 in bash scripts that run python tests.
- L12: When running Python test scripts from /tmp that import project modules, set PYTHONPATH=. before invoking python.

## COMMON COMMANDS

Activate venv: source .venv/Scripts/activate
Run bot: python bot.py (requires BOT_TOKEN in .env file)
Run tests: pytest (available from Phase 4 onward)
Check git state: git log --oneline --decorate
Check tags: git tag -l

## WHAT NOT TO DO

Do NOT commit .env, data/, __pycache__/, *.pyc, or .venv/ directories.
Do NOT use print() in bot code - use the logging module instead.
Do NOT use parse_mode="Markdown" with user input - use MarkdownV2 with escape_markdown.
Do NOT assume the virtual environment is active - check $VIRTUAL_ENV.
Do NOT trust verbal reports - always demand raw command output as evidence.
