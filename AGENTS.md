# Development Rules for HW6

## Scope

- Preserve the existing K-POP Schedule Hub design, dashboard, navigation, schedule management, and GitHub Pages version.
- Keep the HW6 implementation simple and manageable for a university assignment.
- Do not modify or commit `README-local-backup.md`.
- Do not commit or push automatically. The user must perform commits, pushes, and Pull Request actions.

## TDD workflow

1. Write the failing pytest tests first.
2. Run `pytest` and verify that the expected tests fail for the intended reason.
3. Stop and let the user commit the test-only changes.
4. Implement only after the user explicitly approves implementation.
5. Run all tests again and verify the expected behavior.
6. Never combine test and implementation commits. Preserve the separate TDD commit history.
7. For accepted review findings, create a test commit first and a separate fix commit.

## Testing and external services

- Never call a real LLM, ChatKHU/FactChat API, or any network service from automated tests.
- Mock the LLM/API boundary in offline tests, including valid responses, invalid JSON, API failures, timeouts, and retries.
- The real ChatKHU API must be tested manually or in a separately marked, explicitly opt-in integration test at least once; it must never run in the normal pytest suite.
- Never expose API keys in source code, tests, logs, screenshots, Docker images, workflow output, or commits.
- Use `FACTCHAT_API_KEY` for the API credential.

## Delivery and review

- Run the full test suite before deployment.
- Verify `/health` reports the deployed Git commit version and that deployment checks compare it with the expected commit.
- Include correctness, security, and deployment reviews by three subagents. Fix accepted findings with separate test and fix commits.
- Merge the feature branch through a Pull Request without squashing the TDD commit history.
