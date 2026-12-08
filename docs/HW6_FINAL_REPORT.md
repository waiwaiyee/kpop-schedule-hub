# HW6 Final Assignment Report

Repository: `waiwaiyee/kpop-schedule-hub`  
Pull Request: #1 — `HW6: AI-powered K-pop Schedule Hub`  
Feature branch: `feature/hw6-ai-schedule`  
Base branch: `main`

## 1. Rules and tests

| Requirement/rule | Implementation or evidence |
| --- | --- |
| Preserve existing frontend and GitHub Pages | Existing frontend retained; `static.yml` remains test-gated and deploys staged public assets. |
| KST event/deadline handling | Validation and deadline logic use `Asia/Seoul`. |
| Invalid extracted items | Invalid items are discarded and counted. |
| Invalid JSON retry | Exactly one retry is implemented and covered by offline tests. |
| Fallback/manual entry | Missing key, API failure, invalid responses, and no-valid-result cases use fallback or manual-entry recommendation. |
| Confirmation before persistence | Extraction returns drafts; saving requires explicit confirmation. |
| SQLite persistence/duplicates | Repository persistence and duplicate prevention are implemented and tested. |
| Secret handling | API keys are runtime-only; normal tests use mocked transports. |
| Test-first history | Separate TDD test and implementation commits are preserved. |
| Full local test result | `109 passed, 4 warnings in 2.14s` was previously verified. |

## 2. LLM feature, validation, and fallback

The Smart Import flow accepts Korean announcements and returns confirmation-ready schedule drafts. Results pass schema validation, date/time and deadline validation, KST normalization, and duplicate checks before persistence.

Verified real FactChat extraction:

- Provider: FactChat
- Model: `gpt-5.6-luna`
- Method: `llm`
- Artist: PLAVE
- Event: `2026-12-24 20:00 Asia/Seoul`
- Category: `comeback`
- Confirmation/save: successful
- Database retrieval: successful
- Metrics delta: 1 LLM call, 0 failures, 0 discarded items, 0 fallback executions

Known limitation: Korean title encoding appeared corrupted in Windows PowerShell. The root cause is unverified and investigation is deferred.

## 3. Three-subagent review findings

Three independent reviews were completed:

- Correctness: validation, KST behavior, persistence, duplicate handling, and frontend compatibility.
- Security: authentication, rate limiting, secret provisioning, prompt delimiting, CORS, and public artifact scope.
- Deployment: CI ordering, immutable image tags, health/version checks, rollback, and Pages preservation.

Findings and subsequent hardening are documented in `docs/SECURITY_REVIEW.md`. Accepted findings were handled through separate test and implementation commits.

## 4. CI/CD and rollback evidence

The workflow is test-gated:

```text
test → build and push immutable SHA image → verify-container
```

Verified successful run:

- Workflow: Build and Push Docker Image #8
- Run ID: `48139485142`
- Commit: `b556c11`
- Duration: 1 minute 23 seconds
- `test`: passed
- `build`: passed
- `verify-container`: passed
- Production SSH deploy: intentionally skipped
- Evidence: https://github.com/waiwaiyee/kpop-schedule-hub/actions/runs/48139485142

The runner verification started the image, checked `/health.status == ok`, `/health.database == ok`, and exact SHA version matching, then verified isolated rollback and restored persistent schedule data. This is temporary GitHub-hosted runner execution, not persistent production hosting.

### Controlled blocked-test evidence

Workflow #9 provides the controlled gating demonstration:

- Run ID: `48142738836`
- Commit: `2889a78`
- Branch: `evidence/hw6-test-gating`
- Duration: 24 seconds
- `test`: failed intentionally
- `build`: skipped
- `verify-container`: skipped
- `deploy`: skipped
- `production_deploy`: `false`
- Evidence: https://github.com/waiwaiyee/kpop-schedule-hub/actions/runs/48142738836

This proves that failing tests block Docker build, runner verification, and deployment. The deliberately failing test was confined to the temporary evidence branch and is absent from `feature/hw6-ai-schedule`. The earlier zero-job workflow failure is not used as gating evidence.

## Submission status

Before merging PR #1, confirm the final PR checks are green, the documentation commit is pushed, and the professor-required screenshots are attached or linked. Merge without squashing so the TDD history is preserved.
