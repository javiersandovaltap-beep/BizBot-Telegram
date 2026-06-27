PROJECT OVERVIEW
This is a Telegram bot for small businesses built with python-telegram-bot v21 and SQLite.
The stack includes Python 3.9+, python-telegram-bot v21, SQLite, python-dotenv, and APScheduler.
Currently at git tag v0.1-stable, with Phase 1 closed and 6 critical bugs resolved.

ENVIRONMENT SETUP
To activate the virtual environment: source .venv/Scripts/activate (in Git Bash).
To install dependencies: pip install -r requirements.txt.
Python version: 3.14.5 (any version >= 3.9 is acceptable).
Note: PYTHONIOENCODING=utf-8 is required for Windows (see rule L11).

PROJECT STRUCTure
Tracked files at v0.1-stable:
- bot.py: Main bot entry point
- config.py: Configuration management
- database.py: SQLite database operations
- handlers/: Directory containing message and callback handlers
- requirements.txt: Python dependencies
- .env.example: Example environment variables
- README.md: Project documentation
- faqs.json: Frequently asked questions data
Scripts phase1_b*.sh are local tooling scripts (not tracked in git).

OPERATIONAL RULES (HARD RULES)
Do not assume anything about the project until you see it
Do not propose diffs without evidence
Prompts in plain text without markdown when they include commands
Pure ASCII in .md files edited by Claude Code
One change per commit. Conventional commits: fix(BXX):, feat(BXX):, etc
Tag at end of each phase: vX.Y-stable
Hypothesis failed twice is forbidden without new evidence
3-layer validation: py_compile, import, real evidence
Byte-level verification when in doubt
User pastes raw evidence. Do not trust Claude Code verbal reports
Lessons learned documented live in SESSION_STATE.md
Senior false alarms acknowledged with "withdraw the alert"

3-LAYER VALIDATION
Layer 1: Run python -m py_compile <file> to check syntax.
Layer 2: Run python -c "import <module>" with BOT_TOKEN set in environment to check imports.
Layer 3: Gather real evidence via Telegram client test or pytest mock (in Phase 4+).
Note: Do not mix layers - run them in strict order.

COMMIT CONVENTION
Format: <type>(BXX): <description>
Types: fix, feat, refactor, docs, chore, test
One change per commit (no mixing unrelated fixes).
Include a multi-line body explaining why and what was validated.

PHASE WORKFLOW
Each phase has a clear entry and exit criterion.
Tag the repository at the end of each phase (e.g., v0.0-baseline, v0.1-stable).
SESSION_STATE.md is the source of truth for the current phase.
Read SESSION_STATE.md first, then update it after each commit.

MODEL ROUTING (3 slots)
opus (main) -> Minimax M2.7: for planning and long reasoning tasks
sonnet (subagent) -> Nemotron: for mechanical edits and validation
haiku -> GLM-5.1: for mechanical fixes (experimental)
Reference: see AGENTS.md for the full routing policy.

KEY LESSONS (pointer)
See SESSION_STATE.md for the full lessons list.
The four most critical lessons are:
L01: Use English only in all project files and communications.
L09: Always activate the virtual environment before running commands.
L11: Set PYTHONIOENCODING=utf-8 on Windows to avoid encoding issues.
L12: Document lessons learned live in SESSION_STATE.md after each change.

COMMON COMMANDS
Activate venv: source .venv/Scripts/activate
Run bot: python bot.py (requires BOT_TOKEN in .env file)
Run tests: pytest (available from Phase 4 onward)
Check git state: git log --oneline --decorate
Check tags: git tag -l

WHAT NOT TO DO
Do NOT commit .env, data/, __pycache__/, *.pyc, or .venv/ directories.
Do NOT use print() in bot code - use the logging module instead.
Do NOT use parse_mode="Markdown" with user input - use MarkdownV2 with escape_markdown.
Do NOT assume the virtual environment is active - check $VIRTUAL_ENV.
Do NOT trust verbal reports - always demand raw command output as evidence.