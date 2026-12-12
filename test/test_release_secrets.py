import os
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CHECKER = ROOT / "scripts" / "check_release_secrets.sh"
REQUIRED_SECRETS = (
    "WINDOWS_SIGNING_CERTIFICATE",
    "WINDOWS_SIGNING_PASSWORD",
    "APPLE_CERTIFICATE",
    "APPLE_CERTIFICATE_PASSWORD",
    "APPLE_ID",
    "APPLE_APP_SPECIFIC_PASSWORD",
    "APPLE_TEAM_ID",
)


def _run(secret_values):
    environment = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), **secret_values}
    return subprocess.run(
        ["bash", str(CHECKER)],
        check=False,
        capture_output=True,
        text=True,
        env=environment,
    )


def test_missing_release_secrets_fail_and_name_only_missing_values():
    result = _run({})

    assert result.returncode == 1
    assert "Missing required signing secrets:" in result.stderr
    assert all(name in result.stderr for name in REQUIRED_SECRETS)


def test_configured_release_secrets_pass_without_printing_values():
    values = {name: f"placeholder-{index}" for index, name in enumerate(REQUIRED_SECRETS)}
    result = _run(values)

    assert result.returncode == 0
    assert result.stdout == ""
    assert result.stderr == ""
    assert all(value not in result.stdout + result.stderr for value in values.values())


def _run_allow_unsigned(secret_values, tmp_path):
    output = tmp_path / "github_output"
    output.write_text("", encoding="utf-8")
    environment = {
        "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
        "GITHUB_OUTPUT": str(output),
        **secret_values,
    }
    result = subprocess.run(
        ["bash", str(CHECKER), "--allow-unsigned"],
        check=False,
        capture_output=True,
        text=True,
        env=environment,
    )
    return result, output.read_text(encoding="utf-8")


def test_allow_unsigned_reports_unsigned_instead_of_failing(tmp_path):
    result, output = _run_allow_unsigned({}, tmp_path)

    assert result.returncode == 0
    assert output.strip() == "signed=false"
    assert "Missing signing secrets" in result.stdout


def test_allow_unsigned_reports_signed_when_every_secret_is_set(tmp_path):
    values = {name: f"placeholder-{i}" for i, name in enumerate(REQUIRED_SECRETS)}
    result, output = _run_allow_unsigned(values, tmp_path)

    assert result.returncode == 0
    assert output.strip() == "signed=true"
    assert all(value not in result.stdout + result.stderr for value in values.values())


def test_release_workflow_publishes_labelled_unsigned_builds_when_unsigned():
    release = (ROOT / ".github" / "workflows" / "cross-platform-release.yml").read_text(
        encoding="utf-8"
    )

    assert "check_release_secrets.sh --allow-unsigned" in release
    assert "signed: ${{ steps.gate.outputs.signed }}" in release
    assert "codesign --force --deep --sign -" in release
    assert "Unsigned build:" in release
