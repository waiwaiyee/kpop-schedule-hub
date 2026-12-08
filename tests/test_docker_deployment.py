from pathlib import Path
import re


ROOT = Path(__file__).parents[1]
DOCKERFILE = (ROOT / "Dockerfile").read_text(encoding="utf-8")
DOCKER_WORKFLOW = (ROOT / ".github" / "workflows" / "docker.yml").read_text(encoding="utf-8")
STATIC_WORKFLOW = (ROOT / ".github" / "workflows" / "static.yml").read_text(encoding="utf-8")


def test_docker_image_contains_fastapi_service_and_frontend():
    assert "requirements.txt" in DOCKERFILE
    assert "backend" in DOCKERFILE
    assert "uvicorn" in DOCKERFILE
    assert "index.html" in DOCKERFILE


def test_docker_image_declares_runtime_configuration_and_sqlite_volume():
    assert "SCHEDULE_DB_PATH" in DOCKERFILE
    assert "VOLUME" in DOCKERFILE
    assert "healthcheck" in DOCKERFILE.lower()
    assert "/health" in DOCKERFILE


def test_chatkhu_credentials_are_injected_only_at_runtime():
    assert "FACTCHAT_API_KEY" not in DOCKERFILE
    assert "DEPLOY_RUNTIME_ENV_B64" in DOCKER_WORKFLOW
    assert "base64 -d > /etc/kpop-schedule-hub/runtime.env" in DOCKER_WORKFLOW
    assert "--env-file /etc/kpop-schedule-hub/runtime.env" in DOCKER_WORKFLOW


def test_dockerignore_excludes_secrets_databases_and_local_artifacts():
    dockerignore = ROOT / ".dockerignore"
    assert dockerignore.exists()
    content = dockerignore.read_text(encoding="utf-8")
    for pattern in (".env", "*.db", "*.sqlite*", "__pycache__", ".git"):
        assert pattern in content


def test_health_reports_explicit_commit_version_and_database_status(monkeypatch, tmp_path):
    monkeypatch.setenv("GIT_COMMIT_SHA", "abc1234")
    monkeypatch.setenv("SCHEDULE_DB_PATH", str(tmp_path / "schedules.sqlite3"))
    from fastapi.testclient import TestClient
    from backend.app.api.schedules import create_app

    response = TestClient(create_app()).get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "database": "ok",
        "version": "abc1234",
    }


def test_docker_workflow_tests_builds_sha_tags_and_deploys_with_health_gate():
    assert "pytest" in DOCKER_WORKFLOW
    assert "GITHUB_SHA" in DOCKER_WORKFLOW or "github.sha" in DOCKER_WORKFLOW
    assert "health" in DOCKER_WORKFLOW.lower()
    assert "deploy" in DOCKER_WORKFLOW.lower()
    assert "rollback" in DOCKER_WORKFLOW.lower()
    assert not re.search(r"(?m)(?:image|tags?|IMAGE)\s*[:=].*:latest\b", DOCKER_WORKFLOW)


def test_production_pipeline_separates_test_build_deploy_with_needs_and_secret_isolation():
    assert re.search(r"(?m)^  test:\s*$", DOCKER_WORKFLOW)
    assert re.search(r"(?m)^  build:\s*$", DOCKER_WORKFLOW)
    assert re.search(r"(?m)^  deploy:\s*$", DOCKER_WORKFLOW)
    assert re.search(r"(?ms)^  build:.*?\n    needs: test", DOCKER_WORKFLOW)
    assert re.search(r"(?ms)^  deploy:.*?\n    needs: build", DOCKER_WORKFLOW)
    test_job = DOCKER_WORKFLOW.split("\n  build:", 1)[0]
    build_job = DOCKER_WORKFLOW.split("\n  build:", 1)[1].split("\n  deploy:", 1)[0]
    assert "FACTCHAT_API_KEY" not in test_job
    assert "FACTCHAT_API_KEY" not in build_job
    assert "docker push" not in test_job
    assert "docker push" not in build_job
    assert "FACTCHAT_API_KEY" in DOCKER_WORKFLOW.split("\n  deploy:", 1)[1]


def test_static_pages_workflow_remains_test_gated_and_static():
    assert "pytest" in STATIC_WORKFLOW
    assert "actions/deploy-pages" in STATIC_WORKFLOW
