# AGENTS.md - Model Routing Policy

## INTRODUCTION
This file defines the 3-model routing policy for Claude Code in the proyecto3_telegram_bot project. Claude Code uses 3 slots (opus/sonnet/haiku) that route to different real models via proxy. This document answers which model goes in which slot, what each model is good at, when to use each model, when to fall back, and anti-patterns to avoid. This is an experiment (Phase 5 will compare the 3 models empirically). Reference SESSION_STATE.md for live updates and lessons learned.

## THE 3 MODELS

### opus
Slot: opus (main)
Real model: Minimax M2.7
Strengths:
- Excels at planning and long reasoning tasks
- Strong at architectural decisions and complex problem solving
- Better at handling abstract reasoning and multi-step logic
Weaknesses:
- Prone to timeout under free API load (see L02 in SESSION_STATE.md)
- Overkill for simple mechanical tasks
- Higher latency than smaller models
Best use cases:
- Architecture planning and design decisions
- Complex bug analysis requiring deep reasoning
- Writing comprehensive documentation or plans
- Tasks requiring synthesis of multiple information sources

### sonnet
Slot: sonnet (subagent)
Real model: Nemotron
Strengths:
- Excellent for mechanical edits and validation tasks
- Reliable for syntax checking and import validation
- Good at applying established patterns consistently
Weaknesses:
- Less capable at novel problem-solving or creative tasks
- May struggle with ambiguous requirements requiring interpretation
- Not ideal for long-context reasoning chains
Best use cases:
- Implementing try/except blocks and validation logic
- Applying regex validation and input sanitization
- Making mechanical code changes (formatting, refactoring)
- Running validation checks and syntax verification
- Phase 1 bug fixes (B03-B06 and similar mechanical tasks)

### haiku
Slot: haiku
Real model: GLM-5.1 (experimental)
Strengths:
- Fast responses for simple mechanical tasks
- Efficient at boilerplate code generation
- Lower latency for quick iterative changes
Weaknesses:
- Prone to verbal reports instead of raw command output (L04)
- Display corruption in recap despite correct file output (L08)
- Less reliable for complex reasoning or ambiguous tasks
- Experimental model with less proven track record
Best use cases:
- Simple mechanical fixes (try/except wrapping, basic validation)
- Boilerplate code generation
- Quick iterative changes where speed is prioritized
- Tasks requiring minimal reasoning but high speed

## ROUTING POLICY
Use this decision tree to select the appropriate model:
1. Planning tasks (long reasoning, architectural decisions) -> opus
2. Mechanical edits (try/except, validation, formatting) -> sonnet
3. Experimental fixes / boilerplate generation -> haiku
The senior (human reviewer) decides routing, not Claude Code itself. Always consult with the senior before assigning tasks to models.

## FALLBACK RULES
- If a model times out (L02), fall back to the next model in chain: opus -> sonnet -> haiku
- If a model fails the same bug twice (hard rule 7), fall back to the next model in chain
- Timeouts under free API load are transient (per project policy) and do NOT disqualify a model permanently
- Fallback chain: opus -> sonnet -> haiku (as documented in SESSION_STATE.md phase 0)

## COST AND TIMEOUT CONSIDERATIONS
- Free APIs have rate limits and occasional 600s timeouts (L02)
- Long structured outputs (>200 lines) increase timeout risk
- Mitigation: split long tasks into atomic sub-prompts
- Mitigation: for mechanical tasks, prefer scripts (bash) over Claude Code (per Phase 1 lessons)
- Monitor timeout patterns and report to senior for model reassignment

## ANTI-PATTERNS
Do NOT:
- Trust verbal reports from any model (L04, hard rule 10)
- Assume a model verified state without cross-check (L13)
- Use opus for trivial mechanical tasks (waste of reasoning)
- Use haiku for complex architectural decisions
- Switch models mid-bug without senior approval
- Use parse_mode="Markdown" with user input (use MarkdownV2 with escape_markdown)
- Commit .env, data/, __pycache__/, *.pyc, or .venv/ directories
- Use print() in bot code - use logging module instead
- Assume virtual environment is active - check $VIRTUAL_ENV

## REVISION
This file will be revised in Phase 5 (post-mortem) with empirical observations from the experiment. Reference SESSION_STATE.md for live updates and lessons learned as they are documented.