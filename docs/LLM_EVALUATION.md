# Real ChatKHU Evaluation Evidence

This document records the professor-required real LLM verification. The normal pytest suite remains offline and never uses a real API key or network call.

## Evaluation status

**Status:** Phase 1 verified locally; production deployment evidence remains pending.

No production deployment or rollback result is recorded here. The following local Phase 1 results were verified manually.

## Verified Phase 1 results

### Offline test suite

- Pytest: **109 passed, 4 warnings in 2.14s**.

### Backend health

| Field | Verified value |
| --- | --- |
| Health status | `ok` |
| Database status | `ok` |
| Version | `local` |

### Real LLM extraction

| Field | Verified value |
| --- | --- |
| Provider | FactChat |
| Model | `gpt-5.6-luna` |
| Real LLM extraction | Successful |
| Extraction method | `llm` |
| Requires confirmation | `true` |
| Manual entry required | `false` |
| Timezone | `Asia/Seoul` |
| Artist | PLAVE |
| Date | `2026-12-24` |
| Time | `20:00` |
| Category | `comeback` |
| Confirmation and save | Successful |
| Database retrieval | Successful |

### Metrics

| Metric | Initial | Final | Delta |
| --- | ---: | ---: | ---: |
| LLM calls | 0 | 1 | +1 |
| LLM failures | 0 | 0 | 0 |
| Discarded items | 0 | 0 | 0 |
| Fallback executions | 0 | 0 | 0 |

### Known limitation

The Korean title encoding appeared corrupted in Windows PowerShell. The root cause remains unverified. This limitation was recorded without investigation or code changes.

## Previously verified Docker evidence

The following results were recovered from a previous verification session. They apply to the Docker image and Dockerfile used during that session and are not presented as fresh verification of the latest hardened Dockerfile.

| Check | Previously verified result |
| --- | --- |
| Docker image build | Successful |
| Container startup | Successful |
| Container health | Healthy |
| `/health` status | `ok` |
| `/health` database status | `ok` |
| `/health` version | `local` |
| SQLite volume persistence | Verified |
| Schedule count before container recreation | 2 |
| Schedule count after container recreation | 2 |
| Regression tests at that time | 89 passed, 1 warning |

Fresh verification of the latest hardened Dockerfile remains unrecorded. The previous persistence evidence is retained and was not repeated.

The runner-based verification path is documented separately as temporary CI execution; it is not a substitute for persistent production hosting.

## Verified runner-based Docker workflow

| Field | Verified value |
| --- | --- |
| Workflow | Build and Push Docker Image #8 |
| Run ID | `48139485142` |
| Commit | `b556c11` |
| Overall status | Success |
| `test` job | Passed |
| `build` job | Passed |
| `verify-container` job | Passed |
| Production deploy | Intentionally skipped |
| Duration | 1 minute 23 seconds |
| Workflow URL | https://github.com/waiwaiyee/kpop-schedule-hub/actions/runs/48139485142 |

The GitHub-hosted runner started the immutable image, verified container health, database status, and exact commit SHA, then completed isolated rollback and persistent-data verification. This runner deployment is temporary CI execution only; it is not persistent production hosting and does not provide a permanent public service.

## Verified failed-test gating evidence

| Field | Verified value |
| --- | --- |
| Workflow | Docker workflow #9 |
| Run ID | `48142738836` |
| Commit | `2889a78` |
| Branch | `evidence/hw6-test-gating` |
| Duration | 24 seconds |
| `test` job | Failed intentionally |
| `build` job | Skipped |
| `verify-container` job | Skipped |
| `deploy` job | Skipped |
| `production_deploy` | `false` |
| Workflow URL | https://github.com/waiwaiyee/kpop-schedule-hub/actions/runs/48142738836 |

This controlled run demonstrates that a failing test blocks Docker build, runner verification, and deployment. The deliberately failing test exists only on the temporary evidence branch and is absent from `feature/hw6-ai-schedule`.

## Verified GitHub and Pull Request evidence

The following repository and CI results were verified from GitHub screenshots and are recorded as external evidence:

| Field | Verified value |
| --- | --- |
| Repository | `waiwaiyee/kpop-schedule-hub` |
| Pull Request | #1 — `HW6: AI-powered K-pop Schedule Hub` |
| Pull Request status | Open |
| Base branch | `main` |
| Feature branch | `feature/hw6-ai-schedule` |
| Total commits | 39 |
| Changed files | 52 |
| Latest verified commit | `edafd95` |
| Pull Request CI #7 | Successful, 23 seconds |
| Pull Request CI #8 | Successful, 26 seconds |

Separate TDD test and implementation commits are preserved.

## Secure procedure

1. Use an authorized secret-management process. Do not paste the key into chat, source files, screenshots, shell history, or committed files.
2. Set values only in the current PowerShell process:

   $env:FACTCHAT_API_KEY = "<runtime-secret>"
   $env:FACTCHAT_BASE_URL = "https://<approved-factchat-host>/v1/gateway"
   $env:FACTCHAT_MODEL = "<approved-model-name>"
   $env:SCHEDULE_DB_PATH = "$PWD\\data\\llm-evaluation.sqlite3"

3. Start the local service or already-built container with those environment variables. Never add the key to a Dockerfile, build argument, frontend file, LocalStorage value, or image tag.
4. Submit an authorized Korean announcement, for example:

   PLAVE 컴백은 2026년 12월 24일 오후 8시에 공개됩니다.

5. Inspect only extraction_method, schedules, warnings, and the four approved counters. Do not print headers, environment variables, credentials, or sensitive raw announcement text.
6. A successful real-LLM case should show extraction_method: "llm". If fallback occurs, record the safe failure category and do not claim successful LLM extraction.
7. Clear the current-session variables:

   Remove-Item Env:FACTCHAT_API_KEY, Env:FACTCHAT_BASE_URL, Env:FACTCHAT_MODEL

## Required metrics record

Complete this table only from an actual authorized run:

| Metric | Value | Evidence source | Status |
| --- | ---: | --- | --- |
| LLM calls | 1 | `/api/metrics` | Verified |
| LLM failures | 0 | `/api/metrics` | Verified |
| Discarded items | 0 | `/api/metrics` | Verified |
| Fallback executions | 0 | `/api/metrics` | Verified |

Also record, without secrets:

- Evaluation date/time and timezone: Local Phase 1 run; timezone `Asia/Seoul`.
- Announcement language/category: Korean / `comeback`.
- Expected artist/date/time/timezone: PLAVE / `2026-12-24 20:00` / `Asia/Seoul`.
- Observed artist/date/time/timezone: PLAVE / `2026-12-24 20:00` / `Asia/Seoul`.
- Extraction method: `llm`.
- Whether confirmation was required before saving: Yes; save succeeded after confirmation.
- Safe model/base URL identifiers: FactChat / `gpt-5.6-luna`.

## Offline regression evidence

Committed tests use fake transports and mocked responses for valid JSON, invalid JSON, retry, failures, fallback, discarded items, metrics, and security behavior. This demonstrates deterministic application behavior, not a real ChatKHU network call.

## Deployment evidence status

The repository contains Docker health/version checks, immutable SHA image tags, separate test/build/deploy jobs, persistent SQLite volume handling, and rollback logic. Actual remote deployment, real ChatKHU execution inside the deployed container, and rollback execution remain Pending until independently verified without exposing secrets.
