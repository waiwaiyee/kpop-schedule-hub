# HW6 Security Review

Three independent read-only reviews were completed before security hardening:

| Reviewer | Area | Result |
| --- | --- | --- |
| Ohm | Correctness | Duplicate preview handling and deadline-status API integration are the main follow-ups; core validation, confirmation, persistence, and frontend save behavior were verified. |
| Bohr | Security | High-risk gaps are missing authentication/authorization, missing rate limiting, and unreliable remote secret provisioning. |
| Parfit | Deployment | High-risk gaps are remote secret provisioning, public HTTP exposure, and missing production access controls; rollback health verification and Pages artifact scope also need attention. |

## Findings

### High

- No authentication or authorization protects schedule extraction, schedule persistence, schedule reads, or metrics. Affected file: `backend/app/api/schedules.py`. Recommendation: require an application token in protected deployments and place public traffic behind an authenticated HTTPS gateway.
- No rate limiting or request-size control protects `/api/schedules/extract`. Affected file: `backend/app/api/schedules.py`. Recommendation: add configurable application limits and enforce stronger edge limits at the gateway.
- The SSH deployment command does not reliably provision `FACTCHAT_*` values to the remote shell. Affected file: `.github/workflows/docker.yml`. Recommendation: use protected host-side secret configuration or a deployment secret manager without logging values.

### Medium

- CORS is not authentication. Affected file: `backend/app/api/schedules.py`. Recommendation: retain explicit origins and add authentication/network controls.
- Announcement text is untrusted model input and is not clearly delimited as data. Affected file: `backend/app/chatkhu_client.py`. Recommendation: explicitly label announcement content as untrusted data and require schema-only output.
- GitHub Pages currently uploads the whole repository. Affected file: `.github/workflows/static.yml`. Recommendation: publish only a staged static-asset directory.
- Rollback does not verify restored-container health. Affected file: `.github/workflows/docker.yml`. Recommendation: poll the restored `/health` endpoint while preserving the SQLite volume.

### Lower priority

- Frontend rendering uses `innerHTML` in legacy display paths; keep escaping and category allowlists centralized. Affected files: `app.js`, `upload/app.js`.
- Mixed-language and Korean merchandise fallback coverage needs additional regression tests. Affected file: `backend/app/extraction.py`.
- The Docker base image is tag-pinned rather than digest-pinned. Affected file: `Dockerfile`.
- Deployment SSH key cleanup and known-host provisioning should be hardened in CI. Affected file: `.github/workflows/docker.yml`.

## Proposed security architecture

Application-level protections:

- `KPOP_REQUIRE_AUTH=true` in production, with a runtime-only `KPOP_API_AUTH_TOKEN`; fail closed if production authentication is enabled without a token.
- Bearer authentication for `/api/schedules`, `/api/schedules/extract`, and `/api/metrics`; health remains unauthenticated for container orchestration.
- Configurable extraction rate limit through `KPOP_AI_RATE_LIMIT` and a bounded `KPOP_MAX_ANNOUNCEMENT_LENGTH`.
- Sanitized client errors that never include API keys, authorization headers, raw exception strings, or announcement content.
- Prompt delimiting that treats announcements as untrusted data and preserves strict server-side validation and confirmation-before-save.
- ChatKHU credentials supplied only through runtime environment/secret management.

Production edge protections:

- HTTPS reverse proxy or API gateway in front of the container.
- Authentication/session termination, IP/user rate limiting, request-body limits, and firewall restriction of port 8000.
- Secret manager or protected host environment for `FACTCHAT_API_KEY`, `FACTCHAT_BASE_URL`, and `FACTCHAT_MODEL`.
- GitHub Pages remains public static content and never receives the backend token or ChatKHU key. A public Pages frontend must call an authenticated gateway using a secure session mechanism; it must not embed a shared bearer secret.

Local development may explicitly set `KPOP_REQUIRE_AUTH=false`, but production configuration must not silently fall back to that default.
