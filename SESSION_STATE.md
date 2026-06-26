# SESSION_STATE.md - Project source of truth

Last update: 2026-06-26 (Phase 0 - baseline)

## 1. What this project is

Telegram bot for small businesses built with python-telegram-bot v21
and SQLite. Features: interactive FAQs, support ticket system, basic
admin panel. Stack: Python 3.9+, SQLite, python-dotenv, APScheduler.

## 2. Current state

- Current phase: 0 - Recovery (baseline in progress)
- Current tag: none yet (v0.0-baseline pending commit)
- Commits on master: 0
- Open bugs: 12 (B01-B11 detected in analysis + B12 scheduler
  pending for Phase 3)
- Tests: 0
- Coverage: 0%

## 3. Phase plan

- Phase 0 - Recovery: git init, .gitignore, SESSION_STATE.md baseline [IN PROGRESS]
- Phase 1 - Critical blockers: B01-B06 (validate BOT_TOKEN, /contacto,
  try/except /cerrar, try/except faq_answer, escape Markdown, logging)
- Phase 2 - Workflow discipline: CLAUDE.md, AGENTS.md, ALTERNATIVES.md,
  honest README
- Phase 3 - Stabilization: B07-B12 (absolute DB_PATH, replace INSERT OR
  REPLACE, FAQ cache, ADMIN_IDS, remove/justify APScheduler, scheduler.py
  with configurable ticket auto-close)
- Phase 4 - Hardening: tests with pytest-asyncio + Update mocks,
  coverage >= 60% in database.py and handlers/
- Phase 5 - Reflection: post-mortem, final README with badges, v1.0 tag

## 4. Model routing table (3 slots)

Claude Code slot | Real model           | Role
-----------------|----------------------|------------------------
opus (main)      | Minimax M2.7         | Planning, long reasoning
sonnet (subagent)| Nemotron             | Mechanical edits, validation
haiku            | GLM-5.1              | Mechanical fixes (experiment A)

Policy: starting from B03, mechanical fixes go to haiku (GLM-5.1). If
GLM-5.1 fails the same bug twice, fall back to Nemotron (hard rule 7).

Phase 0 note: opus (Minimax M2.7) timed out on initial long prompt
(see L02). Switched to haiku (GLM-5.1) with split sub-prompts. GLM-5.1
performed well on mechanical tasks but gives verbal reports instead of
raw output (L04) and its recap display corrupts content (L08).

## 5. Hard rules (summary)

1. Do not assume anything about the project until you see it (done).
2. Do not propose diffs without evidence (analysis already done).
3. Prompts in chat as plain text without markdown when they include
   commands or backticks. No ##, no **, no triple-backtick blocks.
   Use 4-space indentation. .txt downloadable file only when nested
   backticks are unavoidable. EXCEPTION (L05): when prompt content
   contains # or __ that must reach bash verbatim, use base64 encoding
   instead of plain text.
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

L03 (2026-06-26): When a previous model invocation times out mid-task,
it may have already created files on disk, made commits with lying
messages (commit references SESSION_STATE.md which does not exist),
AND created tags. A timeout is NOT a no-op. Always verify filesystem
state AND git state with ls -la + git log --oneline + git show
HEAD:<file> + git tag -l before assuming clean baseline. Mitigation:
prefer nuclear option (delete .git, restart) when the commit is
broken or the message lies.

L04 (2026-06-26): GLM-5.1 tends to give verbal reports of success
("Created X with EXACT content, verified with cat -A") instead of
pasting raw command output. Always demand raw cat / wc / grep
outputs explicitly. Verbal reports violate hard rule 10 and are
not acceptable evidence. The model may also selectively skip
verification commands and report them as done.

L05 (2026-06-26, CONFIRMED): Plain text prompts transmitted via
Claude Code CLI are silently corrupted by markdown rendering in the
input pipeline. Specifically: # at line start is interpreted as H1
heading and stripped; __pycache__ patterns may be interpreted as
bold and the __ stripped. Two different models (Minimax M2.7 and
GLM-5.1) produced identical corruption on the same prompt content
(.gitignore with # Secrets and __pycache__/), confirming the issue
is in transmission, not model behavior. Mitigation: encode prompt
content that contains # or __ as base64 and decode in the bash
command (echo '<b64>' | base64 -d > file). Base64 uses only
[A-Za-z0-9+/=] which do not trigger markdown rendering. Verified
with sha256sum match on roundtrip.

L06 (2026-06-26): "Claude Code uses Git Bash on Windows" (lesson 6
inherited from proyecto2) is still valid in proyecto3 setup. The
user-facing Claude Code CLI runs in PowerShell but Claude Code
delegates command execution to Git Bash internally. Unix-style
commands (cat, grep, sed, base64, sha256sum, heredoc) work as
expected. Senior should NOT assume PowerShell semantics when
designing prompts.

L07 (2026-06-26): Senior jargon alert: "CWD" assumes Unix
background. Prefer explicit Spanish phrasing like "el directorio
donde esta bot.py" when addressing the user. Inside prompts to
Claude Code, "CWD" is acceptable because Claude Code understands
Unix terminology.

L08 (2026-06-26): Claude Code recap/display may corrupt content in
the response pipeline (output direction) even when the file on disk
is correct. In sub-prompt 1.2, Claude Code recap showed corrupt
.gitignore content (missing # and __) but sha256sum returned the
correct hash. When sha256 and cat/recap disagree, trust sha256.
The display corruption is separate from the input corruption (L05).
Mitigation: always verify with sha256sum, never trust recap or
verbal reports.

## 8. Detected bugs (backlog)

ID  | Description                                   | Phase
----|-----------------------------------------------|-----
B01 | Validate BOT_TOKEN on config import           | 1
B02 | Implement /contacto handler                   | 1
B03 | Wrap try/except in /cerrar                    | 1
B04 | Wrap try/except in faq_answer callback        | 1
B05 | Escape Markdown in /ticket and /admin         | 1
B06 | Add logging.basicConfig + error handler       | 1
B07 | Absolute DB_PATH relative to __file__         | 3
B08 | Replace INSERT OR REPLACE with ON CONFLICT    | 3
B09 | FAQ cache with mtime check                    | 3
B10 | ADMIN_IDS parsing returns [] if not set       | 3
B11 | Remove APScheduler from requirements or use   | 3
B12 | Implement scheduler.py with auto-close        | 3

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

## 10. Change log

- 2026-06-26 Phase 0 attempt 1 (opus/Minimax M2.7): timed out after
  600s. Left broken state: git init done, minimal .gitignore (4 lines)
  committed with lying message referencing SESSION_STATE.md, tag
  v0.0-baseline created. SESSION_STATE.md never created. Working tree
  .gitignore corrupted (truncated to 11 lines, missing # and __).
- 2026-06-26 Phase 0 attempt 2 (haiku/GLM-5.1): nuclear recovery.
  Deleted .git/ and corrupt .gitignore. Fresh git init. Created
  .gitignore via base64 decode (L05 workaround). SHA256 verified:
  6af90386b2e847cf482626c579cdf8e5aa82e600888bc4f2cab64191687382b7.
  No commit yet. SESSION_STATE.md pending.
- 2026-06-26 Phase 0 attempt 2 continued: SESSION_STATE.md created
  via base64 decode. This file. Pending commit and tag.

## 11. Next step

Phase 0 - Final: commit .gitignore + SESSION_STATE.md with message
"chore: bootstrap - git init, .gitignore, SESSION_STATE.md baseline".
Tag v0.0-baseline. Then Phase 1 begins with bug B01 (validate
BOT_TOKEN on config import). Model for B01: to be decided (opus
timed out, haiku works for mechanical tasks).
