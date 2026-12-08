import re
from pathlib import Path


ROOT = Path(__file__).parents[1]
DOCKERFILE = (ROOT / "Dockerfile").read_text(encoding="utf-8")
DOCKER_WORKFLOW = (ROOT / ".github" / "workflows" / "docker.yml").read_text(encoding="utf-8")
STATIC_WORKFLOW = (ROOT / ".github" / "workflows" / "static.yml").read_text(encoding="utf-8")


def test_remote_deployment_provisions_runtime_secrets_without_logging_values():
    assert "FACTCHAT_API_KEY" in DOCKER_WORKFLOW
    assert "KPOP_API_AUTH_TOKEN" in DOCKER_WORKFLOW
    assert "DEPLOY_RUNTIME_ENV_B64: ${{ secrets.DEPLOY_RUNTIME_ENV_B64 }}" in DOCKER_WORKFLOW
    assert "base64 -d" in DOCKER_WORKFLOW
    assert "--env-file /etc/kpop-schedule-hub/runtime.env" in DOCKER_WORKFLOW
    if "docker build" in DOCKER_WORKFLOW.lower():
        assert "FACTCHAT_API_KEY" not in DOCKER_WORKFLOW.lower().split("docker build", 1)[1]


def test_production_deployment_requires_https_reverse_proxy_and_private_api_port():
    assert "https://" in DOCKER_WORKFLOW
    assert "8000" in DOCKER_WORKFLOW
    assert "127.0.0.1:8000" in DOCKER_WORKFLOW or "expose" in DOCKER_WORKFLOW.lower()
    assert (ROOT / "deploy" / "nginx.conf").exists() or (ROOT / "deploy" / "Caddyfile").exists()


def test_all_ssh_commands_use_trusted_known_hosts_and_cleanup_keys_with_trap():
    assert "known_hosts" in DOCKER_WORKFLOW
    assert "StrictHostKeyChecking=yes" in DOCKER_WORKFLOW
    assert re.search(r"trap .*deploy_key.*EXIT", DOCKER_WORKFLOW, re.IGNORECASE | re.DOTALL)


def test_rollback_verifies_restored_health_and_version_before_reporting_completion():
    rollback = DOCKER_WORKFLOW.lower().split("rollback", 1)[-1]
    assert "docker start" in rollback
    assert "/health" in rollback
    assert "version" in rollback
    assert "kpop-schedule-data" in rollback


def test_pages_artifact_contains_only_public_frontend_assets():
    assert "staging" in STATIC_WORKFLOW.lower() or "artifact" in STATIC_WORKFLOW.lower()
    assert "backend" not in STATIC_WORKFLOW.split("path:", 1)[-1]
    assert "Dockerfile" not in STATIC_WORKFLOW.split("path:", 1)[-1]
    assert "README-local-backup.md" not in STATIC_WORKFLOW.split("path:", 1)[-1]


def test_docker_base_image_is_digest_pinned():
    assert re.search(r"^FROM\s+[^\s@]+@sha256:[0-9a-f]{64}", DOCKERFILE, re.MULTILINE)


def test_production_configuration_fails_closed_without_required_security_settings():
    assert "KPOP_REQUIRE_AUTH" in DOCKER_WORKFLOW
    assert "KPOP_API_AUTH_TOKEN" in DOCKER_WORKFLOW
    assert "GITHUB_PAGES_ORIGIN" in DOCKER_WORKFLOW
    assert "FACTCHAT_BASE_URL" in DOCKER_WORKFLOW


def test_frontend_contains_no_shared_authentication_or_chatkhu_secret():
    for path in (ROOT / "index.html", ROOT / "app.js", ROOT / "upload" / "index.html", ROOT / "upload" / "app.js"):
        content = path.read_text(encoding="utf-8")
        assert "FACTCHAT_API_KEY" not in content
        assert "KPOP_API_AUTH_TOKEN" not in content
        assert "Authorization" not in content


def test_existing_immutable_sha_and_volume_contracts_remain_present():
    assert "github.sha" in DOCKER_WORKFLOW
    assert "kpop-schedule-data:/data" in DOCKER_WORKFLOW
    assert "pytest" in DOCKER_WORKFLOW
