# Production deployment boundary

The repository now supplies the container, health endpoint, immutable image tag, rollback workflow, and an example HTTPS reverse-proxy configuration. The reverse proxy in `deploy/nginx.conf` must be installed with real certificates and a real server name; its example certificate paths are intentionally not usable production credentials.

Required protected GitHub Actions secrets:

- `DEPLOY_HOST`, `DEPLOY_USER`, `DEPLOY_SSH_KEY`
- `DEPLOY_KNOWN_HOSTS`
- `DEPLOY_RUNTIME_ENV_B64`: base64-encoded deployment environment file containing `FACTCHAT_API_KEY`, `FACTCHAT_BASE_URL`, `FACTCHAT_MODEL`, `KPOP_REQUIRE_AUTH=true`, `KPOP_API_AUTH_TOKEN`, and `GITHUB_PAGES_ORIGIN`

The runtime environment file is written only to the deployment host and passed with Docker `--env-file`; it is never copied into the image or frontend artifact. Port `8000` is bound to `127.0.0.1` and must not be published directly. Nginx terminates HTTPS, applies edge rate limits, and proxies to the private container port.

GitHub Pages receives only the staged root frontend files. It cannot contain the shared backend token or ChatKHU key. Browser access from Pages therefore requires an authenticated gateway/session mechanism; a shared bearer token must never be embedded in public JavaScript.

Rollback restores the previous container and the existing `kpop-schedule-data` volume. The workflow verifies the restored health response and version, then exits nonzero so the failed deployment remains visible.

## Runner-based HW6 verification

The `verify-container` job is the assignment-aligned deployment verification path. It runs after the test-gated Docker Hub build, starts the immutable SHA image on the GitHub-hosted runner, verifies `/health`, database status, and the exact commit SHA, then performs an isolated rollback while checking restored persistent data. This runner deployment is temporary and is not persistent production hosting.

The SSH `deploy` job remains available as an optional production path and can be enabled only through manual workflow dispatch with `production_deploy=true`. It still requires the separate SSH/server secrets listed above.
