# SESSION_STATE.md - Project source of truth

Last update: 2026-06-27 (Phase 4 - hardening, step 4)

## 1. What this project is

Telegram bot for small businesses built with python-telegram-bot v21
and SQLite. Features: interactive FAQs, support ticket system, basic
admin panel, scheduler for ticket auto-close. Stack: Python 3.9+,
SQLite, python-dotenv, APScheduler. Test suite: pytest + pytest-asyncio
+ pytest-cov (28 database tests + 41 handler tests).

## 2. Current state

- Current phase: 4 - Hardening (3/4 steps done)
- Current tag: v0.3-stable (Phase 3 closed)
- Next tag: v0.4-stable (after step 5 of Phase 4, the finalize script)
- Commits on master: 25 (1 bootstrap + 6 P1 + 5 P2 + 6 P3 + 7 P4)
- Open bugs: 0 (B13 was the last debt, now CLOSED)
- Tests: 69 (28 database + 13 start + 14 tickets + 14 admin)
- Coverage: database.py 100%, handlers not yet measured

## 3. Phase plan

- Phase 0 - Recovery [DONE on 2026-06-26]
  Tag v0.0-baseline. Files: .gitignore, SESSION_STATE.md (baseline).
- Phase 1 - Critical blockers [DONE on 2026-06-27]
  Tag v0.1-stable. Bugs B01-B06 resolved.
- Phase 2 - Workflow discipline [DONE on 2026-06-27]
  Tag v0.2-stable. Files: CLAUDE.md, AGENTS.md, ALTERNATIVES.md,
  SESSION_STATE.md rewritten.
- Phase 3 - Stabilization [DONE on 2026-06-27]
  Tag v0.3-stable. Bugs B07-B12 resolved (B11 skipped, resolved by B12).
  Technical debt B13 detected in B08, deferred to Phase 4.
- Phase 4 - Hardening [IN PROGRESS]
  Step 1: B13 (refactor get_conn) [DONE]
  Step 2: pytest setup + database tests [DONE]
  Step 3: handler tests with 3-model experiment [DONE]
    - 3a: tests/test_start.py (GLM-5.1/haiku) [DONE]
    - 3b: tests/test_tickets.py (Nemotron/sonnet) [DONE]
    - 3c: tests/test_admin.py (Minimax/opus) [DONE]
  Step 4: cleanup .gitignore + update SESSION_STATE.md [IN PROGRESS]
  Step 5: tag v0.4-stable [PENDING]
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
  reserved for docs (Phase 2) and test design (Phase 4).

Empirical observations from Phase 4 Step 3 (3 handler test files):
- GLM-5.1/haiku (test_start.py): 232 lines, 13 tests, 3 warnings (L19:
  AsyncMock on sync upsert_user). Functional but technically imprecise.
  Used manual monkey-patching. Naming: test_<handler>_T<n>_<desc>.
- Nemotron/sonnet (test_tickets.py): 377 lines, 14 tests, 0 warnings.
  Correctly used MagicMock for sync functions. More verbose than GLM-5.1.
  Self-debugged markdown escape assertion. Used emojis in assertions (L20).
- Minimax/opus (test_admin.py): 257 lines, 14 tests, 0 warnings, cleanest.
  Used unittest.mock.patch (vs manual monkey-patch), assert_awaited_once(),
  exact match assertions, sample_ticket() helper. Best of the 3.
  Self-debugged Unicode arrow in docstring (respected ASCII for docstrings
  while keeping emojis in assertions).
- Phase 5 post-mortem verdict: opus confirmed best for technical reasoning
  tasks. haiku struggles with sync/async mocking distinction. sonnet is
  solid but verbose.

## 5. Hard rules (summary)

1. Do not assume anything about the project until you see it (done).
2. Do not propose diffs without evidence (analysis already done).
3. Prompts in chat as plain text without markdown when they include
   commands or backticks. Use 4-space indentation. .txt downloadable
   file only when nested backticks are unavoidable.
4. Pure ASCII in SESSION_STATE.md, CLAUDE.md, AGENTS.md,
   ALTERNATIVES.md. EXCEPTION (L20): .py test files may contain
   emojis in assertions when testing emoji behavior.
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
__exit__, tracked as debt B13. RESOLVED in Phase 4 (B13 closed).

L18 (2026-06-27): SQLite's datetime('now') has 1-second
resolution. Tests that create multiple records and rely on
created_at ordering must NOT use time.sleep() with sub-second
delays - they will all get the same timestamp and ordering
becomes non-deterministic. Either sleep >= 1 second (slow)
or set created_at explicitly via UPDATE after INSERT. The
latter is preferred for test speed and determinism. Discovered
in phase4_step2_pytest_setup.sh when test_get_last_ticket_
returns_most_recent failed because 3 tickets inserted with
0.01s sleep all got the same created_at.

L19 (2026-06-27): When mocking sync functions in async test
context, use MagicMock NOT AsyncMock. AsyncMock causes
RuntimeWarning "coroutine was never awaited" when the sync
function is called without await. GLM-5.1 made this mistake
in tests/test_start.py (mocked sync upsert_user as AsyncMock,
producing 3 RuntimeWarnings). Nemotron and Minimax correctly
used MagicMock for sync database functions. Mitigation: read
the function signature before choosing mock type. If the
function is `def` (not `async def`), use MagicMock. If
`async def`, use AsyncMock.

L20 (2026-06-27): The "Pure ASCII" rule (hard rule 4) applies
ONLY to .md files edited by Claude Code (SESSION_STATE.md,
CLAUDE.md, AGENTS.md, ALTERNATIVES.md). Python files (.py) may
contain non-ASCII (emojis, accented strings) when the code
under test contains them. For example, tests/test_tickets.py
needs yellow/green circle emojis in assertions to verify
that handlers/tickets.py uses them correctly. Forbidding
non-ASCII in test files would make it impossible to test
emoji behavior. EXCEPTION: docstrings and comments in .py
files SHOULD still be ASCII (Minimax respected this by
changing Unicode arrow to -> in docstrings while keeping
emojis in assertions). Discovered in phase4_step3b_verify
when Nemotron included 17 non-ASCII chars (all emojis) in
test_tickets.py.

Note on L04-L08: Five lessons (L04, L05, L06, L07, L08) were
initially drafted during Phase 0 but later retracted as
"thread noise" rather than transferable project lessons. They
are NOT documented here. If AGENTS.md or other files reference
L04 or L08, those refer to observations about model behavior
during this specific project (e.g. GLM-5.1 tending to give
verbal reports instead of raw output), not formal lessons. For
formal lessons, see L01, L02, L03, L09-L20.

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
B13 | Refactor get_conn() to close connections      | 4     | CLOSED

All 13 bugs CLOSED. No open bugs.

## 9. Design decisions

- scheduler.py: implemented with ONE single job (auto-close tickets
  after N days). Environment variable TICKET_AUTO_CLOSE_DAYS=7
  (configurable). Job runs every 24h (efficiency over precision).
  Justifies the APScheduler dependency (resolves B11). Tickets
  closed by the job get status 'cerrado-auto' (distinct from
  manual 'cerrado') for operator traceability.
- Layer 3 dual: 3a (real Telegram) postponed until Phase 5 if token
  available. 3b (pytest-asyncio mocks) implemented in Phase 4
  (69 tests). Document both in final README.
- No deploy (systemd, Docker) until Phase 4 is complete.
- No real BotFather token: end-to-end Telegram validation postponed.
  Layers 1-2 validate syntax and imports. Layer 3b (pytest mocks)
  is the validation proxy.
- README honesto postponed to Phase 5 (per user request, so README
  reflects final state, not intermediate).
- Scripts .sh (phase1_b*.sh, phase2_*.sh, phase3_*.sh, phase4_*.sh)
  remain as local tooling, not tracked in git (per user request).
- B11 skipped: APScheduler usage justified by B12 implementation,
  no separate commit needed.
- B13 resolved: get_conn() refactored to @contextmanager with
  explicit close in finally. All callers unchanged.
- Test infrastructure: pytest + pytest-asyncio + pytest-cov.
  Fixtures in tests/conftest.py (tmp_db, initialized_db). Database
  tests use temp DB isolated per test. Handler tests use MagicMock
  for Update and AsyncMock for reply_text.

## 10. Change log

- 2026-06-26 Phase 0 attempt 1 (opus/Minimax M2.7): timed out after
  600s. Left broken state.
- 2026-06-26 Phase 0 attempt 2 (haiku/GLM-5.1, then user-direct):
  nuclear recovery. Tag v0.0-baseline.
- 2026-06-27 Phase 1: 6 critical bugs resolved (B01-B06). Tag
  v0.1-stable.
- 2026-06-27 Phase 2: 4 docs files created (CLAUDE.md by Nemotron
  with fix, AGENTS.md by GLM-5.1, ALTERNATIVES.md by Minimax,
  SESSION_STATE.md v2 by senior). Tag v0.2-stable.
- 2026-06-27 Phase 3: 5 bugs resolved (B07-B12, B11 skipped).
  Technical debt B13 detected. SESSION_STATE.md v3. Tag v0.3-stable.
  Lessons L14-L17.
- 2026-06-27 Phase 4 Step 1 (B13): refactored get_conn() to
  @contextmanager with explicit close in finally. Resolves L17.
  5 functional tests pass (file not locked after with, no leaks,
  commit on success, rollback on exception, no regressions).
- 2026-06-27 Phase 4 Step 2 (pytest setup + database tests):
  installed pytest, pytest-asyncio, pytest-cov. Created
  requirements-dev.txt, pytest.ini, tests/conftest.py,
  tests/test_database.py (28 tests, 100% coverage on database.py).
  Lesson L18 (SQLite datetime resolution).
- 2026-06-27 Phase 4 Step 3a (GLM-5.1/haiku, test_start.py):
  13 tests for handlers/start.py. 232 lines. 3 warnings (L19:
  AsyncMock on sync upsert_user). Self-debugged BOT_TOKEN env.
- 2026-06-27 Phase 4 Step 3b (Nemotron/sonnet, test_tickets.py):
  14 tests for handlers/tickets.py. 377 lines. 0 warnings.
  Correctly used MagicMock for sync functions. Self-debugged
  markdown escape assertion. Lesson L20 (ASCII rule scope).
- 2026-06-27 Phase 4 Step 3c (Minimax/opus, test_admin.py):
  14 tests for handlers/admin.py. 257 lines. 0 warnings. Used
  unittest.mock.patch, assert_awaited_once, exact match
  assertions. Best of the 3 handler test files. Self-debugged
  Unicode arrow in docstring.
- 2026-06-27 Phase 4 Step 4 (senior direct): updated .gitignore
  for pytest artifacts (.coverage, .pytest_cache/, tests/__pycache__/).
  Rewrote SESSION_STATE.md v4 with L18, L19, L20 and Phase 4
  experiment observations. This file.

## 11. Files tracked at v0.3-stable (Phase 3 close)

- .gitignore (Phase 0, updated Phase 4 Step 4)
- SESSION_STATE.md (Phase 0, updated multiple times)
- CLAUDE.md, AGENTS.md, ALTERNATIVES.md (Phase 2)
- bot.py, config.py, database.py, scheduler.py (Phases 1, 3)
- handlers/start.py, handlers/faq.py, handlers/tickets.py,
  handlers/admin.py (Phases 1, 3)
- requirements.txt (Phase 3)

Files added in Phase 4 (tracked after Step 4):
- requirements-dev.txt (Phase 4 Step 2)
- pytest.ini (Phase 4 Step 2)
- tests/__init__.py (Phase 4 Step 2)
- tests/conftest.py (Phase 4 Step 2)
- tests/test_database.py (Phase 4 Step 2, 28 tests)
- tests/test_start.py (Phase 4 Step 3a, 13 tests, GLM-5.1)
- tests/test_tickets.py (Phase 4 Step 3b, 14 tests, Nemotron)
- tests/test_admin.py (Phase 4 Step 3c, 14 tests, Minimax)

Files NOT tracked yet (will be added when modified or in Phase 5):
- faqs.json, handlers/__init__.py, .env.example, README.md

## 12. Next step

Phase 4 Step 5: tag v0.4-stable to close Phase 4.

After Phase 4 closure, Phase 5 begins:
- Post-mortem comparing the 3 models (CLAUDE.md vs AGENTS.md vs
  ALTERNATIVES.md, and test_start.py vs test_tickets.py vs
  test_admin.py)
- Final README with badges (Spanish, per design decision)
- Honest documentation of what the project is and is not
- Tag v1.0-stable

Layer 3a (real Telegram validation) optional if a BotFather token
becomes available; otherwise documented as not executed.
