# HW6 Plan — Product-Level Development with TDD

## Scope and constraints

Build a small FastAPI + SQLite service behind the existing K-POP Schedule Hub frontend. Preserve the current visual design, dashboard, navigation, calendar, artist management, schedule CRUD behavior, and GitHub Pages version. The static Pages deployment must remain usable even when the backend is unavailable.

Do not modify or commit `README-local-backup.md`. Do not commit or push automatically.

All event and application-deadline calculations use `Asia/Seoul` (KST), with timezone-aware datetimes and explicit conversion at API boundaries.

## Target components

```text
frontend (existing vanilla JS/CSS/HTML)
        │ /api/*
        ▼
FastAPI
  ├─ schedule API
  ├─ extraction service
  ├─ validation and duplicate rules
  ├─ metrics
  └─ SQLite repository
```

Keep the backend modules small and pure where possible:

- `validation`: required fields, date/time parsing, KST normalization, and consistency checks.
- `duplicate_detection`: normalized artist/title and schedule identity comparisons.
- `deadline_status`: `no_deadline`, `open`, `closing_soon`, `closed`, or `invalid`.
- `extraction`: validated LLM mapping plus deterministic Korean rule-based parsing.
- `response_schema`: strict LLM JSON/schema validation.
- `metrics`: counters for LLM calls, failures, discarded items, and fallback use.

## Domain rules

1. If an event has a valid date and time, then it is normalized to a KST event start.
2. If a required field is missing or malformed, then that extracted item is invalid and is not persisted.
3. If an application deadline is before the event start, then it is valid.
4. If an application deadline is after the event start, then the item is invalid and is not persisted.
5. If a deadline is before the current KST reference time, then its status is `closed`.
6. If a deadline is within the configured KST closing-soon window, then its status is `closing_soon`.
7. If a deadline is later than the closing-soon window, then its status is `open`.
8. If no deadline is supplied, then its status is `no_deadline`.
9. If normalized artist, title, event start, and category match an existing schedule, then the new item is rejected as a duplicate.
10. If an LLM response is valid JSON with the expected schema, then each item still passes domain validation before persistence.
11. If an LLM response is not valid JSON, then the client retries exactly once; if the retry is invalid, fallback is used.
12. If the API key is missing, the API fails, or extraction produces no valid results, then rule-based fallback is used.
13. If fallback cannot extract reliable required information, then nothing is persisted and the user is offered manual entry.
14. If an extracted response contains both valid and invalid items, then valid items continue through validation and invalid items are discarded.
15. If invalid items are discarded, then the response and service metrics record the exact discarded count.

## AI extraction and fallback

Add an extraction endpoint that accepts Korean announcement text and an optional source URL. The ChatKHU/FactChat client uses `FACTCHAT_API_KEY`, sends a strict JSON schema request, and records each call.

The service must:

1. Count every attempted LLM call.
2. Count API failures, timeouts, invalid JSON, and schema failures.
3. Retry exactly once only for an invalid-JSON response.
4. Discard invalid extracted items rather than failing all valid items.
5. Record the number of discarded items.
6. Use rule-based fallback when the API key is missing, the API fails, or no valid schedule remains.
7. Record fallback invocation counts and the extraction method.
8. Return a manual-entry recommendation when fallback cannot reliably produce a complete schedule.

The fallback should cover a small, documented set of Korean patterns: dates such as `2026년 12월 24일`, times such as `오후 8시`, common categories such as 컴백/콘서트/팬미팅/음악방송, and application phrases such as 신청 기간, 접수 기간, and 응모 마감. It must use the same KST validation and duplicate pipeline as LLM results.

## Persistence and API

Use SQLite with a simple `schedules` table containing:

- artist, title, category
- event start in KST
- optional application deadline in KST
- source text and source URL
- extraction method and validation status
- created/updated timestamps

Enforce duplicate prevention in both domain logic and the repository/database layer where practical.

Provide:

```text
GET    /health
GET    /api/schedules
POST   /api/schedules
PUT    /api/schedules/{id}
DELETE /api/schedules/{id}
POST   /api/schedules/extract
GET    /api/metrics
```

`/api/metrics` should expose service counters without exposing secrets or announcement content unnecessarily.

`/health` must include:

```json
{
  "status": "ok",
  "database": "ok",
  "version": "<deployed git commit>"
}
```

The version comes from an explicit build/deployment value, not from an unreliable runtime Git checkout.

## Frontend integration

Add only the smallest UI additions needed for HW6:

- announcement text input and extraction action;
- validation, duplicate, and fallback warnings;
- application deadline status;
- extraction metrics display;
- manual-entry path when fallback cannot extract reliable information.

Reuse existing modal, card, list, spacing, color, typography, navigation, and calendar patterns. Keep a local/static fallback so the GitHub Pages version remains functional without FastAPI.

## TDD and test strategy

Write tests before each implementation slice and stop after verifying the expected failures so the user can make the test-only commit. Implementation begins only after user approval.

Offline pytest coverage must include:

- pure validation, KST conversion, deadline consistency, and deadline statuses;
- normalization and duplicate prevention;
- valid, malformed, partial, and mixed LLM responses;
- exactly-one-invalid-JSON retry behavior;
- missing-key, API-failure, and no-valid-result fallback behavior;
- discarded-item counts and all metrics counters;
- mocked timeout/429/5xx behavior;
- SQLite repository and duplicate behavior;
- FastAPI endpoint behavior;
- `/health` version and database status;
- manual-entry recommendation when fallback is inconclusive.

No normal automated test may call the network or a real LLM. Perform one explicit real ChatKHU API verification outside the normal offline suite using a secret supplied through `FACTCHAT_API_KEY`. Record any discovered API incompatibility as a regression test using a mock fixture, then remove the secret from the environment and logs.

## Docker and automatic deployment

Use a manageable container setup: FastAPI, existing static assets, SQLite data volume, and a health check. Configure the API key only through deployment secrets/environment variables. Do not bake it into the image.

GitHub Actions should run:

```text
pytest
→ build image tagged with the Git commit SHA
→ deploy automatically to the selected server/environment
→ wait for /health
→ verify /health.version equals the deployed Git SHA
→ run a smoke test
```

The deployment target must be configured explicitly in repository secrets/variables and documented in the workflow. Docker Hub publishing may remain, but it is not sufficient by itself: the workflow must perform the actual server deployment.

Use a previous known-good image/version for rollback. If health or version verification fails, stop promotion and restore the previous version while preserving the SQLite volume. Never promote `latest` before health and version checks succeed.

Keep the existing GitHub Pages workflow and gate it on tests without replacing the static deployment with the backend deployment.

## Three-subagent review

Before merge, run three independent reviews:

1. Correctness: domain rules, TDD coverage, KST behavior, persistence, and frontend compatibility.
2. Security: secret handling, input validation, API exposure, dependency/container risks, and logging.
3. Deployment: CI ordering, real server deployment, health/version verification, rollback, and Pages preservation.

Classify findings as accepted, rejected with rationale, or deferred. For every accepted finding, write a failing regression test first, verify failure, let the user commit the test, then make a separate fix commit and rerun all tests.

## Branch and merge policy

Develop on a feature branch. Keep test and implementation commits separate throughout the TDD sequence. Open a Pull Request into the target branch and merge it without squashing, preserving the full test-first history. No automatic commit, push, or merge is permitted.

## Completion checklist

- Existing UI and GitHub Pages version preserved.
- `README-local-backup.md` unchanged and uncommitted.
- KST used for all event/deadline calculations.
- Invalid extracted items discarded and counted.
- Exactly one retry for invalid JSON.
- Fallback and manual-entry behavior tested.
- LLM/API/fallback metrics exposed without secrets.
- One real API verification completed outside offline pytest.
- Regression tests added for discovered API issues.
- SQLite persistence and duplicate prevention verified.
- Docker health check and automatic server deployment verified.
- `/health` commit version matches deployed commit.
- Rollback path verified.
- Three-subagent review completed.
- TDD commit history preserved through a non-squash Pull Request.
