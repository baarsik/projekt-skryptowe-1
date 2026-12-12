import importlib.util
from io import BytesIO
from pathlib import Path
from unittest.mock import Mock

import pytest


@pytest.fixture
def firewall(monkeypatch):
    script = Path(__file__).resolve().parents[2] / ".github/scripts/migration_firewall.py"
    spec = importlib.util.spec_from_file_location("migration_firewall", script)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    monkeypatch.setenv("AZURE_SQL_RESOURCE_GROUP", "test-group")
    monkeypatch.setenv("AZURE_SQL_SERVER", "test-server")
    monkeypatch.setenv("GITHUB_RUN_ID", "123")
    monkeypatch.setenv("GITHUB_RUN_ATTEMPT", "2")
    monkeypatch.setattr(module, "run", Mock())
    monkeypatch.setattr(module, "urlopen", Mock(return_value=BytesIO(b"8.8.8.8\n")))
    return module


def command(action, *extra):
    return [
        "az", "sql", "server", "firewall-rule", action,
        "--resource-group", "test-group", "--server", "test-server",
        "--name", "rachunki-gha-123-2", "--only-show-errors", "--output", "none", *extra,
    ]


def test_open_allows_only_the_current_runner_address(firewall):
    firewall.update_rule("open")

    firewall.run.assert_called_once_with(
        command("create", "--start-ip-address", "8.8.8.8", "--end-ip-address", "8.8.8.8"),
        check=True, timeout=60,
    )


@pytest.mark.parametrize("address", [b"0.0.0.0", b"10.0.0.1", b"2001:4860::1", b"8.8.8.8/24"])
def test_open_rejects_non_public_ipv4_without_touching_azure(firewall, address):
    firewall.urlopen.return_value = BytesIO(address)

    with pytest.raises(ValueError, match="public IPv4"):
        firewall.update_rule("open")

    firewall.run.assert_not_called()


def test_cleanup_targets_the_same_attempt_without_resolving_its_address(firewall):
    firewall.update_rule("close")

    firewall.urlopen.assert_not_called()
    firewall.run.assert_called_once_with(command("delete"), check=True, timeout=60)
