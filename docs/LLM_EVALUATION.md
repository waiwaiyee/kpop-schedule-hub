# Real ChatKHU Evaluation Evidence

This document records the professor-required real LLM verification. The normal pytest suite remains offline and never uses a real API key or network call.

## Evaluation status

**Status:** Pending final evidence entry.

No real-production evaluation result, screenshot, or deployment result is fabricated here.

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
| LLM calls | Pending | /api/metrics or extraction response | Pending |
| LLM failures | Pending | /api/metrics or extraction response | Pending |
| Discarded items | Pending | extraction response/metrics | Pending |
| Fallback executions | Pending | /api/metrics or extraction response | Pending |

Also record, without secrets:

- Evaluation date/time and timezone: Pending.
- Announcement language/category: Pending.
- Expected artist/date/time/timezone: Pending.
- Observed artist/date/time/timezone: Pending.
- Extraction method: Pending.
- Whether confirmation was required before saving: Pending.
- Safe model/base URL identifiers: Pending.

## Offline regression evidence

Committed tests use fake transports and mocked responses for valid JSON, invalid JSON, retry, failures, fallback, discarded items, metrics, and security behavior. This demonstrates deterministic application behavior, not a real ChatKHU network call.

## Deployment evidence status

The repository contains Docker health/version checks, immutable SHA image tags, separate test/build/deploy jobs, persistent SQLite volume handling, and rollback logic. Actual remote deployment, real ChatKHU execution inside the deployed container, and rollback execution remain Pending until independently verified without exposing secrets.
