# ALTERNATIVES.md - Design Trade-offs Documentation

## INTRODUCTION
This file documents honest design decisions and trade-offs for the proyecto3_telegram_bot.
It represents "thinking out loud" about architectural choices made during development.
Honesty about trade-offs is more valuable than marketing language.

## CURRENT DESIGN
Current architecture based on SESSION_STATE.md and CLAUDE.md:
- SQLite single-file database for storage
- python-telegram-bot v21 with run_polling() for updates
- Single-process, single-tenant architecture
- No caching layer (load_faqs reads disk each call)
- No rate limiting beyond Telegram's built-in limits
- Logging via logging.basicConfig (added in B06)
- No automated tests yet (Phase 4 will add them)
- Handlers separated by concern: start, faq, tickets, admin

## SCALE: WHAT THIS BOT IS DESIGNED FOR
Target: 1-50 concurrent users, single business, single instance
Justifications for current decisions at this scale:
- SQLite is appropriate: Handles thousands of QPS in WAL mode, sufficient for small business
- run_polling is correct: Simpler than webhooks for single instance, no SSL certificate needed
- No cache needed: With only 4 FAQs, OS filesystem cache is sufficient
- No rate limiting needed: Telegram limits to 30 messages per second; small business unlikely to approach this
- These are INTENTIONAL design choices for simplicity, not limitations or bugs

## SCALE: WHAT WOULD CHANGE FOR 1000 USERS
Specific changes if scale grew to ~1000 concurrent users:
- Database: SQLite -> PostgreSQL with connection pool (pgbouncer or SQLAlchemy pool)
  Why: Better concurrent write handling, connection pooling prevents exhaustion
- Execution: run_polling -> webhook (requires HTTPS endpoint)
  Why: Polling becomes inefficient at scale; webhooks push updates reducing latency and server load
- Cache: Add Redis for FAQs and user lookup
  Why: Reduce database load for frequently accessed data; FAQs rarely change but are read frequently
- Rate limiting: Implement token bucket per chat_id
  Why: Prevent abuse or bugs from overwhelming the bot or backend services
- Observability: Structured logging + metrics (Prometheus/Grafana)
  Why: Need visibility into system behavior at scale; structured logs enable better querying
- SQLite operations: Move to run_in_executor to avoid blocking event loop
  Why: Disk I/O can block async event loop; offloading maintains responsiveness

## SCALE: WHAT WOULD CHANGE FOR MULTI-TENANT
If multiple businesses shared the same bot:
- Add businesses table (id, name, contact info, optional bot_token_per_tenant)
- Add tenant_id foreign key to users and tickets tables
- Two schema approaches:
  * Shared schema with tenant_id: Simpler backups, easier cross-tenant analytics
  * Schema-per-tenant: Better isolation, but complex migrations and resource usage
- Routing: Token-based (check Bot token) vs URL-based (subdomain/path)
  * Token-based: Simpler to implement, works with existing Telegram bot model
  * URL-based: Requires multiple bot tokens or proxy, more complex setup
- Admin permissions: Per-tenant, not global
  Why: Business A admins shouldn't manage Business B's tickets or settings
- Trade-off analysis: Shared-schema preferred for simplicity unless strict isolation required

## WHAT WOULD NOT CHANGE
Regardless of scale or tenancy:
- Handler structure (start, faq, tickets, admin modules)
- Business logic (ticket workflow, FAQ interaction)
- Markdown escaping pattern (always use escape_markdown with version 2)
- 3-layer validation discipline (py_compile, import, real evidence)
- Hard rules and operational discipline from CLAUDE.md and SESSION_STATE.md
These are scale-independent concerns that survive architectural growth.

## KEY TRADE-OFFS
Honest assessment of trade-offs made:

| Trade-off | Choice | Benefit | Cost |
|-----------|--------|---------|------|
| Simplicity vs scalability | Chose simplicity | Faster development, easier maintenance | Requires rework at scale |
| Single-tenant vs multi-tenant | Chose single-tenant | Simpler data model, easier backups | Requires multiple bot instances for multiple businesses |
| SQLite vs PostgreSQL | Chose SQLite | Zero config, file-based, simple backups | Limited concurrent write scaling |
| Polling vs webhook | Chose polling | No server/infrastructure needed, simpler setup | Higher latency, polling overhead at scale |

These choices optimize for the current phase (0-50 users) and will be reevaluated in later phases.

## REVISION
This file will be revised in Phase 5 with empirical observations from Phases 3-4.
Tests in Phase 4 will validate current design assumptions and highlight limitations.
See SESSION_STATE.md for live updates and lessons learned during development.