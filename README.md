# K-POP Schedule Hub — HW6

K-POP Schedule Hub is a responsive K-pop planner. HW6 preserves the original dashboard, navigation, calendar, artist management, manual CRUD, LocalStorage behavior, and GitHub Pages version while adding AI-assisted schedule extraction.

## Problem and features

K-pop announcements are often Korean, English, or mixed-language text containing releases, sales, concerts, music shows, and deadlines. Smart Import drafts structured schedules so users can review and edit them before saving.

- AI extraction for Korean, English, and mixed-language announcements.
- Comebacks, concerts, fan meetings, music shows, merchandise, sales, and multiple schedules.
- KST date/time validation, deadline status, duplicate prevention, and invalid-item counts.
- Rule-based fallback and manual-entry warning when extraction is unreliable.
- Explicit confirmation before SQLite persistence.
- Existing dashboard, calendar, artists, manual entry, LocalStorage, and responsive design.
- FastAPI, SQLite, metrics, Docker health checks, immutable images, CI gates, and rollback.

## Architecture

```text
Browser / GitHub Pages / Docker frontend
                 │ HTTPS gateway / /api/*
                 ▼
             FastAPI + CORS
      ┌──────────┼──────────┐
      │          │          │
 Extraction  Validation  Metrics
      │                     │
 ChatKHU + fallback        │
      └──────────► SQLite ◄─┘
```

`POST /api/schedules/extract` returns confirmation-ready drafts and never saves automatically. `POST /api/schedules` requires `confirmed=true` and revalidates before persistence.

## Local installation

```powershell
py -3.12 -m venv .venv
.venv\\Scripts\\Activate.ps1
python -m pip install -r requirements.txt
python -m pip install pytest
```

Required environment variables use placeholders only:

```text
FACTCHAT_API_KEY=<runtime-secret>
FACTCHAT_BASE_URL=https://<approved-factchat-host>/v1/gateway
FACTCHAT_MODEL=<approved-model-name>
SCHEDULE_DB_PATH=data/schedules.sqlite3
GITHUB_PAGES_ORIGIN=https://<your-pages-origin>
KPOP_REQUIRE_AUTH=false
KPOP_API_AUTH_TOKEN=<local-or-runtime-token>
KPOP_AI_RATE_LIMIT=30
KPOP_MAX_ANNOUNCEMENT_LENGTH=5000
GIT_COMMIT_SHA=local
```

Production must set `KPOP_REQUIRE_AUTH=true` and provide the token through protected deployment configuration. No API key or shared token belongs in frontend files, LocalStorage, Dockerfile instructions, or Git history.

## Start locally

```powershell
$env:SCHEDULE_DB_PATH = "data\\schedules.sqlite3"
$env:FACTCHAT_BASE_URL = "https://<approved-factchat-host>/v1/gateway"
$env:FACTCHAT_MODEL = "<approved-model-name>"
$env:FACTCHAT_API_KEY = "<runtime-secret>"
.venv\\Scripts\\python.exe -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

In another terminal:

```powershell
python -m http.server 5500
```

Open `http://127.0.0.1:5500`. Local frontend configuration points API calls to port 8000. Production requires an HTTPS authenticated gateway; port 8000 must remain private.

## Docker

```powershell
docker build -t kpop-schedule-hub:local .
docker volume create kpop-schedule-data
docker run --rm --name kpop-schedule-hub `
  -p 127.0.0.1:8000:8000 `
  -v kpop-schedule-data:/data `
  -e FACTCHAT_API_KEY `
  -e FACTCHAT_BASE_URL `
  -e FACTCHAT_MODEL `
  -e GIT_COMMIT_SHA=local `
  kpop-schedule-hub:local
```

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
```

SQLite persists in `/data`. Deployment verifies `/health`, database status, and commit SHA; failed verification restores the previous container and volume, then fails the workflow.

## Tests

```powershell
.venv\\Scripts\\python.exe -m pytest -q
node --check app.js
node --check upload\\app.js
```

The offline suite covers validation, KST deadlines, duplicate rules, LLM schema/retry/fallback behavior, metrics, SQLite, FastAPI, CORS, frontend runtime behavior, security, Docker, and workflow contracts. Automated tests never call the real LLM.

## AI extraction

Example announcement:

```text
PLAVE 컴백은 2026년 12월 24일 오후 8시에 공개됩니다.
```

Smart Import calls `POST /api/schedules/extract`, displays editable drafts and warnings, then waits for “Confirm and save schedules.” The backend validates required fields, calendar dates, times, categories, KST conversion, and deadline ordering. A deadline before or equal to the event start is valid; a deadline after the event start is rejected.

The LLM must return the defined JSON schema. Invalid JSON receives exactly one retry. Invalid items are discarded and counted. Missing configuration, API failure, or no valid result invokes deterministic fallback. If fallback is inconclusive, the response recommends manual entry. Nothing is persisted automatically.

## CI/CD

- `ci.yml`: PR and feature-branch CI; pytest and Docker build only.
- `docker.yml`: separate `test → build → deploy` jobs. Build pushes an immutable Git SHA image; only deploy accesses protected deployment and ChatKHU runtime secrets.
- `static.yml`: tests and a staged public frontend artifact for GitHub Pages.

Production requires protected repository secrets, a Docker host, trusted SSH host keys, an HTTPS certificate/reverse proxy, firewall restrictions for port 8000, and secure runtime environment provisioning. These external resources are not created automatically.

## TDD and review evidence

Validation, duplicate detection, and deadline status each have separate RED test and GREEN implementation commits. Later TDD cycles cover extraction, ChatKHU, FastAPI, SQLite, metrics, frontend, CORS, security, Docker, and CI contracts. The three-subagent findings and fixes are documented in [docs/SECURITY_REVIEW.md](docs/SECURITY_REVIEW.md); deployment details are in [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md).

## GitHub Pages and privacy

Pages receives public frontend assets only and remains usable when the backend is unavailable. It never receives the ChatKHU key or shared backend token. Public browser access must use an authenticated HTTPS gateway/session design; credentials must not be embedded in public JavaScript.

## Evidence status

Automated and local Docker results are represented by the test history and user-verified runs. Final real ChatKHU extraction inside the deployed Docker container, remote deployment success, and production rollback execution remain pending unless recorded in [docs/LLM_EVALUATION.md](docs/LLM_EVALUATION.md). No results or screenshots are fabricated.
