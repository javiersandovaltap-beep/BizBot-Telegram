# SESSION_STATE.md - Project source of truth

Last update: 2026-06-27 (Phase 3 - stabilization closed, step 6)

## 1. What this project is

Telegram bot for small businesses built with python-telegram-bot v21
and SQLite. Features: interactive FAQs, support ticket system, basic
admin panel, scheduler for ticket auto-close. Stack: Python 3.9+,
SQLite, python-dotenv, APScheduler.

## 2. Current state

- Current phase: 3 - Stabilization (CLOSED)
- Current tag: v0.2-stable (Phase 2 closed)
- Next tag: v0.3-stable (after step 7 of Phase 3, the finalize script)
- Commits on master: 18 (1 bootstrap + 6 Phase 1 + 5 Phase 2 + 6 Phase 3)
- Open bugs: 1 (B13 - debt, see section 8)
- Tests: 0 (Phase 4 will add them)
- Coverage: 0%

## 3. Phase plan

- Phase 0 - Recovery [DONE on 2026-06-26]
  Tag v0.0-baseline. Files: .gitignore, SESSION_STATE.md (baseline).
- Phase 1 - Critical blockers [DONE on 2026-06-27]
  Tag v0.1-stable. Bugs B01-B06 resolved.
- Phase 2 - Workflow discipline [DONE on 2026-06-27]
  Tag v0.2-stable. Files: CLAUDE.md, AGENTS.md, ALTERNATIVES.md,
  SESSION_STATE.md rewritten.
- Phase 3 - Stabilization [DONE on 2026-06-27]
  Tag v0.3-stable (pending finalize script).
  Bugs B07-B12 resolved (B11 skipped, resolved by B12 implementation).
  Technical debt B13 detected in B08, deferred to Phase 4.
- Phase 4 - Hardening [PENDING]
  Tests with pytest-asyncio + Update mocks, coverage >= 60%.
  Address debt B13 (database connection pattern refactor).
- Phase 5 - Reflection [PENDING]
  Post-mortem, final README with badges, tag v1.0-stable.

## 4. Model routing table (3 slots)

Claude Code slot | Real model           | Role
-----------------|----------------------|------------------------
opus (main)      | Minimax M2.7         | Planning, long reasoning
sonnet (subagent)| Nemotron             | Mechanical edits, validation
haiku            | GLM-5.1              | Mechanical fixes (experiment)

See AGENTS.md for the full routing policy.

Empirical observations from Phase 2 (3 docs files):
- Nemotron (CLAUDE.md): structural OK, 3 factual hallucinations, no # in headers.
  Required fix commit. Below expectations for "mechanical edits" slot.
- GLM-5.1 (AGENTS.md): structural OK, 0 hallucinations, proper # headers.
  Above expectations for "experimental" slot. Read SESSION_STATE.md before writing.
- Minimax (ALTERNATIVES.md): structural OK, 0 hallucinations, proper # headers,
  best architectural depth. Met expectations for "planning/reasoning" slot.
  No timeout (1m 46s) - confirms L02 (Phase 0 timeout was transient).

Empirical observations from Phase 3 (6 bugs, all via bash scripts):
- Bash scripts (no Claude Code) used for all 6 bugs. Faster, no timeout risk,
  no hallucination risk for code changes. The experiment shifted: Claude Code
  reserved for docs (Phase 2) and will be used for test design (Phase 4).

## 5. Hard rules (summary)

1. Do not assume anything about the project until you see it (done).
2. Do not propose diffs without evidence (analysis already done).
3. Prompts in chat as plain text without markdown when they include
   commands or backticks. Use 4-space indentation. .txt downloadable
   file only when nested backticks are unavoidable.
4. Pure ASCII in SESSION_STATE.md, CLAUDE.md, AGENTS.md,
   ALTERNATIVES.md.
5. One change per commit. Conventional commits: fix(BXX):, feat(BXX):,
   refactor(BXX):, docs:, chore:, test(BXX)
6. Tag at the end of each phase: vX.Y-stable.
7. Hypothesis failed twice is forbidden without new evidence.
8. 3-layer validation: (1) python -m py_compile (2) python -c import X
   (3) real evidence (Telegram or pytest mock in Phase 4).
9. Byte-level verification when in doubt about encoding or verbal
   reports.
10. User pastes raw evidence. Do not trust Claude Code verbal reports
    about command outputs.
11. Lessons learned are documented here live. Do not batch at the end.
12. Senior false alarms are acknowledged with "withdraw the alert".

## 6. Lessons inherited from proyecto2_scraper_api

1. Invoke-WebRequest in PS 5.1 lies about encoding. Use curl.exe.
2. BS4 ignores from_encoding with Unicode markup.
3. uvicorn is usually not in PATH. Use python -m uvicorn.
4. In-memory cache only clears by restarting the process.
5. Select-String 'import <pkg>' is NOT enough to declare a dep as
   unused (uvicorn case).
6. Claude Code uses Git Bash, not PowerShell. Native cat/grep/sed,
   taskkill //PID for Windows processes. CONFIRMED STILL VALID in
   proyecto3 (see L06).
7. Before Add-Content, verify with Select-String that the content
   does not already exist (avoids duplicates).
8. Claude Code can corrupt UTF-8 in .md files with non-ASCII. Scan
   byte-level after edits.
9. Request curl.exe -o file + Get-Content -Encoding UTF8 to validate
   regressions.
10. Mojibake byte-pattern check applies to the diff, not the full
    file (false positives in files that intentionally contain
    mojibake strings).

## 7. Lessons learned from proyecto3 (live)

L01 (2026-06-26): All Claude Code prompts and editable .md files
(SESSION_STATE.md, CLAUDE.md, AGENTS.md, ALTERNATIVES.md) must be
written in English. Spanish consumes more tokens and Claude Code's
training is predominantly English. README.md may remain in Spanish
as it is human-facing and not edited by Claude Code.

L02 (2026-06-26): Minimax M2.7 (opus slot) via NIM hit 600s decode
timeout on Phase 0 setup prompt with long structured output
(~200 lines SESSION_STATE.md content). Root cause: reasoning-heavy
model + long output exceeded NIM hard timeout. Mitigation: route
mechanical tasks with long structured output to faster models
(Nemotron or GLM-5.1) and/or split into atomic sub-prompts.
Confirmed transient in Phase 2 Step 3 (Minimax completed
ALTERNATIVES.md in 1m 46s without timeout). Timeouts under free
API load do NOT disqualify a model permanently.

L03 (2026-06-26): When a previous model invocation times out mid-task,
it may have already created files on disk, made commits with lying
messages (commit references SESSION_STATE.md which does not exist),
AND created tags. A timeout is NOT a no-op. Always verify filesystem
state AND git state with ls -la + git log --oneline + git show
HEAD:<file> + git tag -l before assuming clean baseline. Mitigation:
prefer nuclear option (delete .git, restart) when the commit is
broken or the message lies.

L09 (2026-06-27): Phase 0 environment setup must include dependency
verification, not just git init + .gitignore + SESSION_STATE.md.
A missing venv or uninstalled deps cause Layer 2 failures that
look like code bugs but are environmental. Mitigation: scripts
that run Layer 2 (import tests) must check VIRTUAL_ENV is set
AND that critical deps (telegram, apscheduler, dotenv) import
successfully, before running the actual fix. Fail fast with
clear message. Applied from B03 onward as pre-check step 0.

L10 (2026-06-27): When testing bash scripts that contain Python
code with backticks (e.g. testing escape_markdown with `char),
DO NOT use python -c "..." with double quotes. Bash interprets
backticks inside double quotes as command substitution even when
escaped with backslash, causing "unexpected EOF while looking for
matching `". Mitigation: write the Python test to a temp file
with heredoc using single-quoted delimiter (cat > file << 'EOF'),
then run python file. This avoids all shell quoting issues.
Applied in B04, B05, B06.

L11 (2026-06-27): Python on Windows uses cp1252 as default stdout
encoding, which cannot encode non-Western chars (emojis, CJK,
etc). When running Python test scripts that may print Unicode
chars via bash, set PYTHONIOENCODING=utf-8 in the environment
before invoking python. Mitigation: all bash scripts that run
python tests should export PYTHONIOENCODING=utf-8 at the top
(after venv check). Applied from B05 onward.

L12 (2026-06-27): When running Python test scripts from /tmp
that need to import modules from the project root, set
PYTHONPATH=. before invoking python. Otherwise Python searches
sys.path and finds nothing. Mitigation: in bash scripts that
run python tests from a temp file, always use
`PYTHONPATH=. python script.py` so the project root is on
sys.path. Applied in B06.

L13 (2026-06-27): Structural verification (sections present,
ASCII pure) does NOT catch content hallucinations. When a model
is asked to document state (file lists, lesson descriptions,
etc), the verification script must ALSO check that factual
claims match reality. Mitigation: for files documenting state,
add cross-checks like 'grep claimed-file against git ls-tree'
and 'grep claimed-lesson-text against SESSION_STATE.md'. A file
that is structurally OK but factually wrong is WORSE than no
file, because it misleads future sessions. Discovered when
Nemotron (CLAUDE.md) hallucinated 5 files not tracked and
3 lesson descriptions that did not match SESSION_STATE.md.
GLM-5.1 and Minimax did NOT hallucinate (both read context
files before writing).

L14 (2026-06-27): In bash, $(pwd) inside `cd /tmp && python -c
"...$(pwd)..."` evaluates AFTER the cd runs, returning the new
CWD (/tmp), not the original project root. This is because &&
is sequential execution, and command substitution happens when
the second command's arguments are constructed (after cd has
run). Mitigation: capture PROJECT_ROOT="$(pwd)" BEFORE the cd,
then use $PROJECT_ROOT inside the python -c string. Applied in
phase3_b07.sh.

L15 (2026-06-27): When passing Git Bash paths ($(pwd) returns
/c/Users/...) to Python on Windows, Python does not understand
the /c/ prefix. It needs C:/Users/... or C:\Users\... format.
Git Bash's automatic path conversion (MSYS path mangling) only
applies to standalone path arguments, NOT to paths embedded
inside string arguments like python -c "...sys.path.insert(0,
'/c/...')...". Mitigation: use `cygpath -m "$PATH"` to convert
to mixed-mode (forward slashes with drive letter: C:/Users/...)
which Python on Windows accepts. Always check `command -v cygpath`
first for portability (Linux/Mac don't have it, use pwd directly).
Applied in phase3_b07.sh.

L16 (2026-06-27): When grepping for absence of a pattern in source
code, beware of false positives from docstrings and comments
that mention the pattern for explanation. Use more specific
patterns like `grep -E '^[[:space:]]*["\x27]*INSERT OR REPLACE'`
to match only SQL statement usage, not docstring mentions.
Discovered in phase3_b08.sh when the docstring explaining the
fix triggered the "INSERT OR REPLACE still present" check.

L17 (2026-06-27): On Windows, open SQLite file handles cannot
be deleted (WinError 32). Even after `with sqlite3.connect(...)
as conn:` exits, the connection is NOT closed (sqlite3's __exit__
only commits/rolls back, doesn't close). The connection stays
open until garbage collection. In test scripts that create temp
DBs and try to delete them, use gc.collect() + try/except
PermissionError to tolerate this. On Linux, unlink succeeds even
on open files (inode persists). The proper fix for production
code is to use a contextmanager that closes the connection in
__exit__, but that is a refactor outside scope of B08. Tracked
as debt B13 for Phase 4.

Note on L04-L08: Five lessons (L04, L05, L06, L07, L08) were
initially drafted during Phase 0 but later retracted as
"thread noise" rather than transferable project lessons. They
are NOT documented here. If AGENTS.md or other files reference
L04 or L08, those refer to observations about model behavior
during this specific project (e.g. GLM-5.1 tending to give
verbal reports instead of raw output), not formal lessons. For
formal lessons, see L01, L02, L03, L09-L17.

## 8. Detected bugs (backlog)

ID  | Description                                   | Phase | Status
----|-----------------------------------------------|-------|--------
B01 | Validate BOT_TOKEN on config import           | 1     | CLOSED
B02 | Implement /contacto handler                   | 1     | CLOSED
B03 | Wrap try/except in /cerrar                    | 1     | CLOSED
B04 | Wrap try/except in faq_answer callback        | 1     | CLOSED
B05 | Escape Markdown in /ticket and /admin         | 1     | CLOSED
B06 | Add logging.basicConfig + error handler       | 1     | CLOSED
B07 | Absolute DB_PATH relative to __file__         | 3     | CLOSED
B08 | Replace INSERT OR REPLACE with ON CONFLICT    | 3     | CLOSED
B09 | FAQ cache with mtime check                    | 3     | CLOSED
B10 | ADMIN_IDS parsing returns [] if not set       | 3     | CLOSED
B11 | Remove APScheduler from requirements or use   | 3     | CLOSED (resolved by B12)
B12 | Implement scheduler.py with auto-close        | 3     | CLOSED
B13 | Refactor get_conn() to close connections      | 4     | OPEN (debt from B08, see L17)

B13 detail: database.py uses `with get_conn() as conn:` which does
NOT close the sqlite3 connection on exit (sqlite3's __exit__ only
commits/rolls back). Connections are released only by garbage
collection. In production this works because the process is short-
lived, but it is incorrect and prevents clean teardown. Fix: convert
get_conn() to a proper contextmanager using contextlib.contextmanager
that yields the connection and closes it in finally. Update all
callers (they already use `with get_conn() as conn:` so no caller
changes needed). This refactor was deferred from B08 to avoid
scope creep; will be addressed in Phase 4 alongside tests.

## 9. Design decisions

- scheduler.py: implemented with ONE single job (auto-close tickets
  after N days). Environment variable TICKET_AUTO_CLOSE_DAYS=7
  (configurable). Job runs every 24h (efficiency over precision).
  Justifies the APScheduler dependency (resolves B11). Tickets
  closed by the job get status 'cerrado-auto' (distinct from
  manual 'cerrado') for operator traceability.
- Layer 3 dual: 3a (real Telegram) postponed until Phase 5 if token
  available. 3b (pytest-asyncio mocks) in Phase 4. Document both in
  final README.
- No deploy (systemd, Docker) until Phase 4 is complete.
- No real BotFather token: end-to-end Telegram validation postponed.
  Layers 1-2 validate syntax and imports.
- README honesto postponed to Phase 5 (per user request, so README
  reflects final state, not intermediate).
- Scripts .sh (phase1_b*.sh, phase2_*.sh, phase3_*.sh) remain as
  local tooling, not tracked in git (per user request).
- B11 skipped: APScheduler usage justified by B12 implementation,
  no separate commit needed.

## 10. Change log

- 2026-06-26 Phase 0 attempt 1 (opus/Minimax M2.7): timed out after
  600s. Left broken state: git init done, minimal .gitignore (4 lines)
  committed with lying message, tag v0.0-baseline created.
  SESSION_STATE.md never created. Working tree .gitignore corrupted.
- 2026-06-26 Phase 0 attempt 2 (haiku/GLM-5.1, then user-direct in
  Git Bash): nuclear recovery. Deleted .git/ and corrupt .gitignore.
  Fresh git init. Created .gitignore via base64 decode (L05 attempt,
  later revised). Created SESSION_STATE.md baseline (215 lines).
  Commit chore: bootstrap. Tag v0.0-baseline.
- 2026-06-27 Phase 1: 6 critical bugs resolved in 6 commits via
  bash scripts (phase1_b01.sh through phase1_b06.sh). Tag v0.1-stable.
  See bug table in section 8 for details. All bugs validated with
  3-layer validation (Layer 1 py_compile + Layer 2 import + Layer 2b
  functional tests + Layer 2c grep verifications).
- 2026-06-27 Phase 2 Step 1 (sonnet/Nemotron): created CLAUDE.md
  (81 lines). Post-commit review found 3 factual hallucinations
  (typo, file list, lesson descriptions). Fixed via phase2_step1_fix.sh
  with cross-check verifications (L13).
- 2026-06-27 Phase 2 Step 2 (haiku/GLM-5.1): created AGENTS.md
  (93 lines). 0 hallucinations. Read SESSION_STATE.md and CLAUDE.md
  before writing. Cited L02, L04, L08, L13 correctly. Best output
  of the 3 models so far in docs generation tasks.
- 2026-06-27 Phase 2 Step 3 (opus/Minimax M2.7): created
  ALTERNATIVES.md (80 lines). 0 hallucinations. No timeout (1m 46s).
  Best architectural depth of the 3 models. Used markdown tables.
  Confirms L02: Phase 0 timeout was transient.
- 2026-06-27 Phase 2 Step 4 (senior direct): rewrote SESSION_STATE.md
  with all accumulated knowledge.
- 2026-06-27 Phase 2 Step 5: tag v0.2-stable created.
- 2026-06-27 Phase 3: 6 bugs resolved in 6 commits via bash scripts
  (phase3_b07.sh through phase3_b12.sh). Bugs B07 (DB_PATH absolute),
  B08 (ON CONFLICT), B09 (FAQ cache), B10 (ADMIN_IDS parsing),
  B12 (scheduler.py). B11 skipped (resolved by B12). Technical debt
  B13 (database connection pattern) detected in B08, deferred to
  Phase 4. Tag v0.3-stable pending finalize script.
  Lessons learned in Phase 3: L14 (pwd in cd && python -c), L15
  (cygpath for Git Bash paths to Python), L16 (grep false positives
  from docstrings), L17 (Windows SQLite file handle + WinError 32).

## 11. Files tracked at v0.2-stable (Phase 2 close)

- .gitignore (Phase 0)
- SESSION_STATE.md (Phase 0, updated in Phase 2 Step 4)
- bot.py (B02, B06)
- config.py (B01)
- handlers/admin.py (B03, B05)
- handlers/faq.py (B04)
- handlers/start.py (B02)
- handlers/tickets.py (B05)
- CLAUDE.md (Phase 2 Step 1 + fix)
- AGENTS.md (Phase 2 Step 2)
- ALTERNATIVES.md (Phase 2 Step 3)

Files added in Phase 3 (will be tracked at v0.3-stable):
- database.py (B08)
- scheduler.py (B12)
- requirements.txt (B12)
- bot.py (updated B12, was already tracked)
- config.py (updated B07, B10, B12, was already tracked)
- handlers/faq.py (updated B09, was already tracked)

Files NOT tracked yet (will be added when modified or in Phase 5):
- faqs.json, handlers/__init__.py, .env.example, README.md

## 12. Next step

Phase 3 Step 7: tag v0.3-stable to close Phase 3.

After Phase 3 closure, Phase 4 begins:
- Bug B13: refactor get_conn() to proper contextmanager (deferred
  from B08, see section 8 for details)
- Tests with pytest-asyncio + Update mocks
- Coverage >= 60% in database.py and handlers/
- Layer 3b validation (pytest mocks) implemented here
- Tag v0.4-stable at the end

Phase 5: post-mortem, final README with badges, tag v1.0-stable.
