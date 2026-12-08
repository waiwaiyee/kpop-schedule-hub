from pathlib import Path


ROOT = Path(__file__).parents[1]
WORKFLOW = (ROOT / ".github" / "workflows" / "docker.yml").read_text(encoding="utf-8")


def test_runner_docker_verification_is_gated_after_tests_and_build():
    assert "  verify-container:" in WORKFLOW
    assert "needs: build" in WORKFLOW
    assert "docker run" in WORKFLOW
    assert "127.0.0.1:18000:8000" in WORKFLOW
    assert "/health" in WORKFLOW


def test_runner_docker_verification_checks_health_database_and_sha():
    verify_job = WORKFLOW.split("  verify-container:", 1)[1]
    assert '"status":"ok"' in verify_job or "status.*ok" in verify_job
    assert '"database":"ok"' in verify_job or "database.*ok" in verify_job
    assert "GITHUB_SHA" in verify_job or "github.sha" in verify_job
    assert "version" in verify_job


def test_runner_rollback_is_isolated_and_preserves_evaluation_volume():
    verify_job = WORKFLOW.split("  verify-container:", 1)[1].split("\n  deploy:", 1)[0]
    assert "rollback" in verify_job.lower()
    assert "docker stop" in verify_job or "docker rm" in verify_job
    assert "docker run" in verify_job
    assert "volume" in verify_job.lower()
    assert "exit 1" not in verify_job


def test_runner_verification_does_not_require_ssh_deployment_secrets():
    verify_job = WORKFLOW.split("  verify-container:", 1)[1].split("\n  deploy:", 1)[0]
    assert "DEPLOY_HOST" not in verify_job
    assert "DEPLOY_SSH_KEY" not in verify_job
    assert "DEPLOY_RUNTIME_ENV_B64" not in verify_job
