# POSTMORTEM.md - 3-Model Experiment Analysis

Date: 2026-06-27
Project: proyecto3_telegram_bot
Phases covered: 2 (docs) and 4 (tests)

## 1. Purpose

This document analyzes the empirical behavior of 3 LLM models used
in this project through Claude Code's 3-slot routing system. The
goal is to derive routing recommendations for future projects and
document what was learned about each model's strengths and
weaknesses in real engineering tasks.

This is NOT a benchmark. Sample size is small (1 task per model in
each phase). Treat conclusions as hypotheses for future validation,
not as definitive rankings.

## 2. Methodology

### 2.1 The 3-slot system

Claude Code (the CLI) routes requests to 3 slots:
- opus (main): used for planning, long reasoning
- sonnet (subagent): used for mechanical edits, validation
- haiku: used for mechanical fixes (experimental)

This project used a custom proxy (free-claude-code-live) to map
these slots to non-Claude models available via free APIs:

| Slot | Real model | Provider |
|------|------------|----------|
| opus | Minimax M2.7 | NIM |
| sonnet | Nemotron (nvidia/llama-3.1-nemotron-70b-instruct) | NIM |
| haiku | GLM-5.1 | ZAI |

### 2.2 The two experiments

**Phase 2 (docs generation):** Each model was given a prompt to
generate one .md file documenting a specific aspect of the project.
All 3 prompts had the same structure: read context files first,
then create the file with required sections, ASCII constraint,
length budget, and verification commands.

| File | Model | Prompt type |
|------|-------|-------------|
| CLAUDE.md | Nemotron (sonnet) | Operational reference |
| AGENTS.md | GLM-5.1 (haiku) | Model routing policy |
| ALTERNATIVES.md | Minimax (opus) | Design trade-offs |

**Phase 4 (test writing):** Each model was given a prompt to write
pytest-asyncio tests for one handler file. All 3 prompts had the
same structure: read context files, create test file with required
test IDs, mocking guidance, run pytest to verify.

| File | Model | Handler tested |
|------|-------|----------------|
| test_start.py | GLM-5.1 (haiku) | /start, /help, /contacto |
| test_tickets.py | Nemotron (sonnet) | /ticket, /estado |
| test_admin.py | Minimax (opus) | /admin, /cerrar |

### 2.3 Evaluation criteria

For each model output, the senior reviewed:
- **Structural correctness:** sections present, ASCII purity, line
  count within budget, file created successfully
- **Factual accuracy:** claims about project state (file lists,
  lesson descriptions, signatures) match reality (L13 cross-check)
- **Technical precision:** correct use of mocking (sync vs async),
  correct parse_mode, correct function signatures
- **Style:** verbosity, naming conventions, helper functions,
  assertion style (substring vs exact match)
- **Self-debugging:** ability to fix issues without senior
  intervention (env vars, syntax errors, failing assertions)
- **Warnings:** pytest warnings indicate technical imprecision
  (L19: AsyncMock on sync functions)

## 3. Phase 2 Results (Docs)

### 3.1 Nemotron (sonnet) - CLAUDE.md

| Criterion | Result |
|-----------|--------|
| Structural | OK: 11/11 sections, 81 lines, ASCII pure |
| Factual accuracy | FAIL: 3 hallucinations |
| Technical precision | N/A (docs, no code) |
| Style | Concise, no # in headers (decision or error?) |
| Self-debugging | Did not verify state before writing |
| Warnings | N/A |

**Hallucinations found:**
1. Typo: "PROJECT STRUCTure" (mixed case) instead of "PROJECT STRUCTURE"
2. File list: mentioned 5 files NOT tracked (database.py, requirements.txt,
   .env.example, README.md, faqs.json) and omitted 2 critical ones
   (.gitignore, SESSION_STATE.md)
3. Lesson descriptions: L01, L09, L12 did not match what
   SESSION_STATE.md actually says

**Senior intervention required:** Fix commit (phase2_step1_fix.sh)
rewrote the file with cross-check verifications (L13).

**Verdict:** Below expectations for "mechanical edits" slot. Did not
read source of truth before writing, hallucinated state.

### 3.2 GLM-5.1 (haiku) - AGENTS.md

| Criterion | Result |
|-----------|--------|
| Structural | OK: 7/7 sections, 93 lines, ASCII pure |
| Factual accuracy | OK: 0 hallucinations |
| Technical precision | N/A (docs, no code) |
| Style | Proper # and ## headers, well-structured |
| Self-debugging | Read SESSION_STATE.md and CLAUDE.md before writing |
| Warnings | N/A |

**Notable:** Cited L02, L04, L08, L13 correctly (all matched
SESSION_STATE.md content). Did NOT hallucinate file lists or lesson
descriptions. Used ### H3 sub-headers for each model section (cleaner
structure than Nemotron's flat list).

**Verdict:** Above expectations for "experimental" slot. Best docs
output of the 3 in Phase 2.

### 3.3 Minimax (opus) - ALTERNATIVES.md

| Criterion | Result |
|-----------|--------|
| Structural | OK: 8/8 sections, 80 lines, ASCII pure |
| Factual accuracy | OK: 0 hallucinations |
| Technical precision | N/A (docs, no code) |
| Style | Proper # and ## headers, used markdown tables |
| Self-debugging | Read 3 context files before writing |
| Warnings | N/A |

**Notable:** Best architectural depth of the 3. Each scaling
change had a specific "Why:" justification. Used markdown table for
trade-off comparison (the other 2 did not). Multi-tenant section
presented 2 options (shared-schema vs schema-per-tenant) with
pros/cons instead of picking one. No timeout (1m 46s) - confirms
L02 (Phase 0 timeout was transient).

**Verdict:** Met expectations for "planning/reasoning" slot. Best
docs output for technical depth.

### 3.4 Phase 2 ranking

1. **Minimax** - best depth, 0 hallucinations, proper formatting
2. **GLM-5.1** - best factual precision, 0 hallucinations, clean structure
3. **Nemotron** - 3 hallucinations, required fix commit

**Surprise:** GLM-5.1 (haiku, the "experimental" slot) outperformed
Nemotron (sonnet, the "mechanical edits" slot) on docs generation.
This contradicts the initial hypothesis that "haiku = mechanical,
sonnet = better for docs."

## 4. Phase 4 Results (Tests)

### 4.1 GLM-5.1 (haiku) - test_start.py

| Criterion | Result |
|-----------|--------|
| Structural | OK: 13/13 tests, 232 lines, ASCII pure |
| Factual accuracy | OK: 0 hallucinations |
| Technical precision | FAIL: AsyncMock on sync upsert_user (L19) |
| Style | Manual monkey-patching, test_<handler>_T<n>_<desc> naming |
| Self-debugging | Fixed BOT_TOKEN env var without senior help |
| Warnings | 3 RuntimeWarnings (coroutine never awaited) |

**Notable:** Used `make_update()` and `make_context()` helper
functions (DRY). Try/finally to restore mocked functions (good
hygiene). But mocked sync `upsert_user` as AsyncMock, causing 3
RuntimeWarnings. Tests pass but warnings indicate technical
imprecision.

**Verdict:** Functional but technically imprecise. Below the bar
set by the other 2 models in Phase 4.

### 4.2 Nemotron (sonnet) - test_tickets.py

| Criterion | Result |
|-----------|--------|
| Structural | OK: 14/14 tests, 377 lines, ASCII pure (with emojis) |
| Factual accuracy | OK: 0 hallucinations |
| Technical precision | OK: correctly used MagicMock for sync functions |
| Style | Manual monkey-patching, emojis in assertions (L20) |
| Self-debugging | Fixed markdown escape assertion (initially wrong) |
| Warnings | 0 |

**Notable:** Read database.py and noticed create_ticket/get_last_ticket
are sync, so used MagicMock (not AsyncMock). Avoided L19. More
verbose than GLM-5.1 (377 vs 232 lines for similar test count).
Self-debugged a markdown escape assertion that initially failed.

**Verdict:** Solid. Correct technical choices, no warnings, but
verbose.

### 4.3 Minimax (opus) - test_admin.py

| Criterion | Result |
|-----------|--------|
| Structural | OK: 14/14 tests, 257 lines, ASCII pure (with emojis) |
| Factual accuracy | OK: 0 hallucinations |
| Technical precision | OK: correctly used MagicMock for sync functions |
| Style | unittest.mock.patch, assert_awaited_once, exact match |
| Self-debugging | Fixed Unicode arrow in docstring (respected ASCII for docs) |
| Warnings | 0 |

**Notable:** Best of the 3. Used `unittest.mock.patch` (cleaner
than manual monkey-patching). Used `assert_awaited_once()` (more
expressive than `await_count == 1`). Used exact match assertions
where appropriate (`assert X == message` vs `assert X in message`).
Added `sample_ticket()` helper function. Self-debugged a syntax
error: initial Unicode arrow in docstring, changed to ASCII `->`
(respecting the constraint that docstrings should be ASCII while
keeping emojis in assertions - distinguished the two correctly).

**Verdict:** Best test output of the 3. Cleanest code, best
assertions, 0 warnings, correct technical choices.

### 4.4 Phase 4 ranking

1. **Minimax** - cleanest, 0 warnings, best assertions, best helpers
2. **Nemotron** - solid, 0 warnings, correct technical choices, verbose
3. **GLM-5.1** - functional but 3 warnings (L19), least precise

**Confirmation:** opus (Minimax) confirmed best for technical
reasoning. The Phase 2 surprise (GLM-5.1 outperforming Nemotron
on docs) did NOT repeat in Phase 4 tests. When the task requires
understanding sync/async distinctions and mocking correctly,
Minimax > Nemotron > GLM-5.1.

## 5. Cross-Phase Comparison

| Aspect | GLM-5.1 (haiku) | Nemotron (sonnet) | Minimax (opus) |
|--------|-----------------|-------------------|----------------|
| **Phase 2 rank** | 2nd (surprise) | 3rd (hallucinations) | 1st (best depth) |
| **Phase 4 rank** | 3rd (L19 warnings) | 2nd (solid) | 1st (cleanest) |
| **Reads context first** | Yes (both phases) | No (P2), Yes (P4) | Yes (both phases) |
| **Hallucinations** | 0 (both phases) | 3 (P2), 0 (P4) | 0 (both phases) |
| **Self-debugging** | Yes (both phases) | Yes (P4) | Yes (both phases) |
| **Technical precision** | Imprecise (L19) | Correct (P4) | Correct (both) |
| **Verbosity** | Concise (232) | Verbose (377) | Balanced (257) |
| **Time** | Fast (~2min) | Medium (~2min) | Slow (~7min P4) |

## 6. Hypotheses for Future Validation

These conclusions are based on 1 sample per model per phase. Treat
as hypotheses, not facts:

**H1: opus (Minimax) is the best choice for tasks requiring
technical reasoning.** Confirmed in both phases. When the task
involves understanding code structure, sync/async distinctions,
or architectural trade-offs, Minimax produced the best output.

**H2: haiku (GLM-5.1) is surprisingly good at docs with factual
cross-checks.** Confirmed in Phase 2 (AGENTS.md) but NOT in Phase 4
(test_start.py with L19). Hypothesis: GLM-5.1 excels at "read and
synthesize" tasks but struggles with "understand and apply technical
distinctions" tasks.

**H3: sonnet (Nemotron) is unreliable for state documentation.**
Confirmed in Phase 2 (3 hallucinations on CLAUDE.md). But Nemotron
was solid in Phase 4 (test_tickets.py, 0 warnings). Hypothesis:
Nemotron is acceptable for code tasks where it can read the code,
but unreliable for docs tasks where it must synthesize state from
memory.

**H4: All 3 models benefit from "read context files first" prompts.**
The prompts in both phases explicitly required reading context files
first. GLM-5.1 and Minimax did this consistently. Nemotron did not
in Phase 2 (hallucinated state) but did in Phase 4 (read database.py
to determine sync/async). The prompt structure matters.

**H5: Self-debugging is a strength of all 3 models.** All 3 models
fixed their own errors without senior intervention in at least one
phase. GLM-5.1 fixed BOT_TOKEN env (P4a). Nemotron fixed markdown
escape assertion (P4b). Minimax fixed Unicode arrow (P4c) and
detected missing context (P2). This suggests the "give model
verification commands and let it iterate" pattern works well.

## 7. Routing Recommendations

Based on this experiment, for future projects using the 3-slot
system:

| Task type | Recommended slot | Rationale |
|-----------|------------------|-----------|
| Architectural reasoning | opus (Minimax) | Best depth, 0 hallucinations |
| Code with sync/async mocking | opus (Minimax) | Correctly distinguished, 0 warnings |
| Docs with factual cross-check | haiku (GLM-5.1) | Read context, 0 hallucinations |
| Docs without state claims | any | All 3 acceptable |
| Mechanical code edits | bash script (not Claude Code) | Faster, no hallucination risk |
| Test writing | opus (Minimax) | Best assertions, cleanest code |
| State documentation (file lists, lessons) | NOT sonnet (Nemotron) | Tends to hallucinate state |

**Key insight:** The original routing in AGENTS.md assigned
"mechanical edits" to sonnet (Nemotron). This experiment suggests
that assignment is risky for tasks involving state documentation.
For pure code edits (try/except, validation), Nemotron is fine.
For docs claiming state, prefer haiku (GLM-5.1) or opus (Minimax).

## 8. Lessons About the Experiment Itself

**E1: Small sample size limits conclusions.** 1 task per model per
phase is not enough for statistical significance. The rankings
could be reversed on a different task. Future projects should
replicate with more samples per model.

**E2: Prompt structure matters as much as model choice.** The
"read context files first" instruction was critical. Nemotron
hallucinated in Phase 2 but not Phase 4 - the difference may be
prompt phrasing, not model capability.

**E3: Self-debugging reduces senior burden.** All 3 models fixed
their own errors when given verification commands. This suggests
the "design prompt with verification + let model iterate" pattern
is more efficient than "model produces + senior fixes."

**E4: Bash scripts beat Claude Code for mechanical tasks.** Phase 3
(6 bugs) used bash scripts exclusively - faster, no timeout risk,
no hallucination risk. Claude Code should be reserved for tasks
requiring reasoning (docs, tests, architecture).

**E5: The 3-slot system is useful for cost/speed optimization.**
Even with free APIs, the 3-slot system allowed routing expensive
reasoning tasks to Minimax (slow but best) and cheap mechanical
tasks to bash (fastest). This is a viable pattern for solo
developers using free API tiers.

## 9. What Was NOT Tested

For completeness, these aspects were not part of the experiment:

- **Code generation (not tests, not docs):** The project used bash
  scripts for all code changes (B01-B13). Claude Code was not used
  for writing production code, only docs and tests.

- **Bug fixing existing code:** No model was asked to fix a bug in
  existing code. All bugs were fixed by the senior writing scripts.

- **Refactoring:** B13 (get_conn refactor) was done by senior + bash.
  No model was asked to refactor.

- **Multi-turn conversations:** Each model got 1 prompt per task.
  Iterative refinement within a session was not tested.

- **Long-form content (>300 lines):** All outputs were under 400
  lines. Behavior on longer outputs is unknown.

## 10. Final Verdict

The 3-model experiment was worthwhile. It produced:

1. **Empirical data** for routing decisions in future projects
2. **3 docs files** (CLAUDE.md, AGENTS.md, ALTERNATIVES.md) with
   different styles, all useful
3. **3 test files** (test_start.py, test_tickets.py, test_admin.py)
   with 41 tests total, all passing
4. **15 lessons learned** (L01-L20) documented in SESSION_STATE.md
5. **A post-mortem** (this file) that a reviewer can read to
   understand the engineering process behind the project

For a portfolio project, this experiment demonstrates:
- Understanding of LLM capabilities and limitations
- Ability to design experiments and derive recommendations
- Honesty about sample size and hypothesis status
- Practical experience with multi-model workflows

The experiment is more valuable than the code itself for
demonstrating senior engineering judgment.
