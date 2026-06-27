# SESSION_STATE.md - Project source of truth

Last update: 2026-06-27 (Phase 2 - workflow discipline, step 4)

## 1. What this project is

Telegram bot for small businesses built with python-telegram-bot v21
and SQLite. Features: interactive FAQs, support ticket system, basic
admin panel. Stack: Python 3.9+, SQLite, python-dotenv, APScheduler.

## 2. Current state

- Current phase: 2 - Workflow discipline (4/5 steps done)
- Current tag: v0.1-stable (Phase 1 closed)
- Next tag: v0.2-stable (after step 5 of Phase 2)
- Commits on master: 11 (1 bootstrap + 6 Phase 1 + 4 Phase 2)
- Open bugs: 6 (B07-B12, all for Phase 3)
- Tests: 0 (Phase 4 will add them)
- Coverage: 0%

## 3. Phase plan

- Phase 0 - Recovery [DONE on 2026-06-26]
  Tag v0.0-baseline. Files: .gitignore, SESSION_STATE.md (baseline).
- Phase 1 - Critical blockers [DONE on 2026-06-27]
  Tag v0.1-stable. Bugs B01-B06 resolved.
- Phase 2 - Workflow discipline [IN PROGRESS]
  Step 1: CLAUDE.md [DONE, fixed after review]
  Step 2: AGENTS.md [DONE]
  Step 3: ALTERNATIVES.md [DONE]
  Step 4: Update SESSION_STATE.md (this commit) [IN PROGRESS]
  Step 5: Tag v0.2-stable [PENDING]
- Phase 3 - Stabilization [PENDING]
  Bugs B07-B12.
- Phase 4 - Hardening [PENDING]
  Tests with pytest-asyncio + Update mocks, coverage >= 60%.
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

Note on L04-L08: Five lessons (L04, L05, L06, L07, L08) were
initially drafted during Phase 0 but later retracted as
"thread noise" rather than transferable project lessons. They
are NOT documented here. If AGENTS.md or other files reference
L04 or L08, those refer to observations about model behavior
during this specific project (e.g. GLM-5.1 tending to give
verbal reports instead of raw output), not formal lessons. For
formal lessons, see L01, L02, L03, L09, L10, L11, L12, L13.

## 8. Detected bugs (backlog)

ID  | Description                                   | Phase | Status
----|-----------------------------------------------|-------|--------
B01 | Validate BOT_TOKEN on config import           | 1     | CLOSED
B02 | Implement /contacto handler                   | 1     | CLOSED
B03 | Wrap try/except in /cerrar                    | 1     | CLOSED
B04 | Wrap try/except in faq_answer callback        | 1     | CLOSED
B05 | Escape Markdown in /ticket and /admin         | 1     | CLOSED
B06 | Add logging.basicConfig + error handler       | 1     | CLOSED
B07 | Absolute DB_PATH relative to __file__         | 3     | OPEN
B08 | Replace INSERT OR REPLACE with ON CONFLICT    | 3     | OPEN
B09 | FAQ cache with mtime check                    | 3     | OPEN
B10 | ADMIN_IDS parsing returns [] if not set       | 3     | OPEN
B11 | Remove APScheduler from requirements or use   | 3     | OPEN
B12 | Implement scheduler.py with auto-close        | 3     | OPEN

## 9. Design decisions

- scheduler.py: implement with ONE single job (auto-close tickets
  after N days). Environment variable TICKET_AUTO_CLOSE_DAYS=7
  (configurable). Job runs every 24h (efficiency over precision).
  Justifies the APScheduler dependency.
- Layer 3 dual: 3a (real Telegram) postponed until Phase 5 if token
  available. 3b (pytest-asyncio mocks) in Phase 4. Document both in
  final README.
- No deploy (systemd, Docker) until Phase 4 is complete.
- No real BotFather token: end-to-end Telegram validation postponed.
  Layers 1-2 validate syntax and imports.
- README honesto postponed to Phase 5 (per user request, so README
  reflects final state, not intermediate).
- Scripts .sh (phase1_b*.sh, phase2_*.sh) remain as local tooling,
  not tracked in git (per user request).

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
  with all accumulated knowledge. This file.

## 11. Files tracked at v0.1-stable

- .gitignore (Phase 0)
- SESSION_STATE.md (Phase 0, will be updated in this commit)
- bot.py (B02, B06)
- config.py (B01)
- handlers/admin.py (B03, B05)
- handlers/faq.py (B04)
- handlers/start.py (B02)
- handlers/tickets.py (B05)

After Phase 2 Step 4 commit, also tracked:
- CLAUDE.md (Phase 2 Step 1 + fix)
- AGENTS.md (Phase 2 Step 2)
- ALTERNATIVES.md (Phase 2 Step 3)
- SESSION_STATE.md (updated, this commit)

Files NOT tracked yet (will be added in Phase 3 when modified):
- database.py, faqs.json, handlers/__init__.py, .env.example,
  README.md, requirements.txt

## 12. Next step

Phase 2 Step 5: tag v0.2-stable to close Phase 2.

After Phase 2 closure, Phase 3 begins:
- Bug B07: absolute DB_PATH relative to __file__ (mechanical, haiku
  or sonnet, or bash script like Phase 1)
- Bug B08: replace INSERT OR REPLACE with ON CONFLICT (requires SQL
  reasoning, opus candidate)
- Bug B09: FAQ cache with mtime check (mechanical, bash script)
- Bug B10: ADMIN_IDS parsing returns [] if not set (mechanical)
- Bug B11: remove APScheduler from requirements or use it (decision)
- Bug B12: implement scheduler.py with auto-close (architectural,
  opus candidate)

Routing for Phase 3 bugs will be decided per-bug based on task type.
