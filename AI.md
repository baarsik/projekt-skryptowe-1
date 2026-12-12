# AI-assisted work log

This file records the scope and results of AI-assisted repository
changes. Coding agents append an entry for each task that changes files, following
[AGENTS.md](AGENTS.md). Entries describe completed work and preserve earlier history.

## Entry template

Copy this template to the end of the log and replace the placeholders:

```markdown
### YYYY-MM-DD — Issue #N or task title

- Scope: Requested goal and boundaries.
- Changes: Work completed, affected files, and material decisions.
```

## Entries

### 2026-10-24 — Issue #6: Documentation

- Scope: Documentation.
- Changes: Added README.md, AI.md. Introduced AI policies. Added a reusable entry template.

### 2026-11-06 — Issues #2/#3: CI/CD

- Scope: Initial CI/CD using existing Azure setup.
- Changes: Configured static frontend and backend deployment, added setup documentation. Enabled deployment with pytest checks and OIDC authentication.

### 2026-11-06 — Issue #2: Pull request checks

- Scope: Backend checks for PRs to main; frontend checks left as TODO.
- Changes: Switched `ci.yml` to Python 3.14, installed Ruff directly, and updated both READMEs; kept deployment CI on main/manual runs and updated setup instructions.

### 2026-11-07 — Issue #15: Alembic migrations, seeding and local SQL

- Scope: Set up initial migrations and repeatable seed data, support independent
  local Docker development, and make Azure deployment depend on migrations.
- Changes: Added connection/settings, bootstrap, schema and transactional seeds
  in `backend/db/`; Alembic configuration/revision in `backend/alembic.ini` and
  `backend/migrations/`; generated `docs/schema.sql` and aligned `docs/schema.md`.
  Extended the existing user-created `compose.yaml`/`.env.example`, added
  `backend/Dockerfile.tools`/`.dockerignore`, and declared database dependencies.
  Added configuration/SQL integration tests and extended packaging tests. Updated
  both workflows and added `.github/scripts/start_test_database.py`. Added a
  separate migration identity/output in hosting/main Bicep and a guarded grants
  script in `infra/sql/`. Updated both READMEs, amended AGENTS.md with strict
  phased compatibility and database/test guidance, and recorded the plan in
  `docs/superpowers/plans/2026-11-07-database-migrations.md`.

### 2026-11-07 — Simplify project documentation

- Scope: Review documentation for relevance, duplication and readability.
- Changes: Shortened README.md to an overview; consolidated developer commands in
  backend/README.md and frontend/README.md and Azure administration in the new
  infra/README.md. Trimmed docs/schema.md to the diagram and key constraints;
  removed deployment narration, obsolete flags and repeated implementation details.
  Updated the AI.md introduction and appended this entry. Kept runnable setup,
  Docker limitations, pending Azure prerequisites and existing agent policies.

### 2026-11-07 — Issues #2/#3: Static frontend export and PR validation

- Scope: Fix Application CI/CD runs #2/#3 in a separate worktree and catch the
  same regressions in pull request CI, preserving the original checkout.
- Changes: Restored export settings in `frontend/next.config.ts`, initialized
  locale in all four `frontend/app/[locale]/` pages, restricted generated locales
  in its layout, added root `frontend/app/(default)/layout.tsx` and `page.tsx`, disabled
  request-based locale detection in `frontend/i18n/routing.ts`, and removed
  `frontend/proxy.ts`. Added `.github/scripts/check_frontend_export.mjs` to check
  localized HTML, links, JS/CSS, the root redirect, and 404; added its command and
  stale-output cleanup to `frontend/package.json`. Both `.github/workflows/ci.yml`
  and `ci-cd.yml` now call the shared `frontend-validation.yml` workflow. Updated
  `README.md`, `frontend/README.md`, and `AGENTS.md`. Kept static hosting and
  the existing Polish default locale; used Node's standard library for artifact
  checks without adding dependencies. Documented the existing ruleset's missing
  required status checks; GitHub repository settings were not changed.

### 2026-11-07 — Merge latest main into Alembic branch

- Scope: Pull latest changes, resolve conflicts, keep documentation minimal and push.
- Changes: Merged main's localized frontend and shared CI validation into the
  Alembic branch. Resolved README.md and frontend/README.md with concise current
  setup/check instructions; combined both AI.md histories and appended this entry.
  Kept the existing database migration gate and separate Azure guide.
### 2026-11-07 — Backend user authentication and database models

- Scope: Backend authentication flow, ER diagram database models, cookie-based JWT, and global route protection.
- Changes: Implemented modular backend in `backend/app/` with auth endpoints (sign-up, sign-in, logout with token revocation, change/reset password), `AuthMiddleware` route protection, and SQLAlchemy models from the ER diagram. Used cookie-stored JWTs, bcrypt hashing, and a stub email service for password resets. Added dependencies (`sqlalchemy`, `pyjwt`, `bcrypt`), automated tests, and updated documentation.

### 2026-12-12 — Issue #15, Application CI/CD run #5

- Scope: Run deployment migrations on a standard GitHub-hosted runner using a
  temporary Azure SQL firewall rule.
- Changes: Updated `.github/workflows/ci-cd.yml` to use `ubuntu-24.04`, wait for
  authenticated SQL access, and run migrations and reference seeding before both
  deployments. Added `.github/scripts/migration_firewall.py` and tests in
  `backend/tests/test_migration_firewall.py`. The helper resolves one public IPv4
  via ipify and names the rule by run ID and attempt to isolate cleanup across
  retries. Added `infra/migration-firewall.bicep`, wired it into `infra/main.bicep`,
  and scoped the role to firewall rule creation and deletion on the SQL server.
  Updated `README.md` and `infra/README.md` with setup and cleanup instructions.
  Local SQL integration tests were skipped with Docker unavailable. Live
  migration verification requires the Azure role and the updated workflow.

### 2026-12-12 — Address authentication PR review feedback and remove SQLite

- Scope: Resolve PR review comments on authentication security, startup DDL, SQL Server integration, `JWT_SECRET_KEY` provisioning/documentation, test database isolation, and sign-in identifier disambiguation, removing SQLite in favor of the Docker SQL Server workflow.
- Changes: Removed `DATABASE_URL`/SQLite fallback and startup `init_db()`/`create_all()` calls from `backend/app/core/config.py`, `backend/app/core/database.py`, `backend/app/core/middleware.py`, and `backend/app/main.py`, wiring the API directly to `backend/db/config.py` with local `.env` loading disabled in `CI` and `APP_ENV=azure`. Unified ORM models in `backend/app/models/` directly onto `backend/db/schema.py` tables, aligned `backend/app/schemas/expenses.py` and `backend/app/schemas/group.py`, added `revoked_tokens` and `password_reset_tokens` in Alembic revision `backend/migrations/versions/20261107_02_auth_tokens.py`, and updated `docs/schema.md` and `docs/schema.sql`. Removed `reset_token` from unauthenticated password-reset HTTP responses and info logs (`backend/app/api/v1/auth.py`, `backend/app/schemas/auth.py`, `backend/app/services/email.py`) and forbade `@` in `username` during registration so sign-in resolves email vs username unambiguously. Replaced the destructive `autouse` test fixture in `backend/tests/conftest.py` with isolated `rachunki_test_*` SQL Server databases guarded by `DB_INTEGRATION_TESTS=1`, updated `backend/tests/test_auth.py`, `backend/tests/test_main.py`, `backend/tests/test_config.py`, `backend/tests/test_database.py`, and `.github/scripts/start_test_database.py`, restored `.gitignore`, and documented/wired `JWT_SECRET_KEY` and Azure SQL App Service settings in `.env.example`, `compose.yaml`, `infra/hosting.bicep`, `infra/main.bicep`, `infra/hosting.dev.bicepparam`, `backend/README.md`, and `infra/README.md`. Live `DB_INTEGRATION_TESTS=1` SQL Server tests were not executed locally because the Docker daemon was stopped.

### 2026-12-12 — Fix T-SQL BIT boolean comparison in password reset confirmation

- Scope: Fix CI failure in `test_password_reset_flow_with_email_stub` against SQL Server (`Incorrect syntax near '0'` on `password_reset_tokens.used IS 0`).
- Changes: Replaced `PasswordResetToken.used.is_(False)` with `PasswordResetToken.used == false()` in `backend/app/api/v1/auth.py` so T-SQL compiles a valid `BIT` equality check (`= 0`) instead of invalid `IS 0`, and added an MSSQL dialect compilation regression test in `backend/tests/test_config.py`.
