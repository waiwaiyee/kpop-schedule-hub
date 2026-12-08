from pathlib import Path


ROOT = Path(__file__).parents[1]
CI = (ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")


def test_ci_runs_for_pull_requests_and_feature_branch_pushes():
    assert "pull_request:" in CI
    assert "branches: [main]" in CI
    assert "push:" in CI
    assert "branches: [feature/hw6-ai-schedule]" in CI


def test_ci_uses_minimal_read_only_permissions_and_no_target_workflow():
    assert "permissions:" in CI
    assert "contents: read" in CI
    assert "pull_request_target" not in CI
    assert "secrets." not in CI
    assert "FACTCHAT_API_KEY" not in CI
    assert "KPOP_API_AUTH_TOKEN" not in CI


def test_ci_runs_python_312_full_tests_and_builds_without_publishing():
    assert 'python-version: "3.12"' in CI
    assert "requirements.txt" in CI
    assert "pytest" in CI
    assert "python -m pytest -q" in CI
    assert "docker build" in CI
    assert "docker push" not in CI
    assert "deploy-pages" not in CI
    assert "DEPLOY_HOST" not in CI
