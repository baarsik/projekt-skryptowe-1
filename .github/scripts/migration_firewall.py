"""Open or remove the Azure SQL firewall rule for one GitHub Actions attempt."""

import argparse
import os
from ipaddress import IPv4Address
from subprocess import run
from urllib.request import urlopen


def runner_ipv4():
    with urlopen("https://api.ipify.org", timeout=10) as response:
        try:
            address = IPv4Address(response.read(64).decode("ascii").strip())
        except ValueError:
            raise ValueError("IP lookup did not return a public IPv4 address") from None
    if not address.is_global or address.is_multicast:
        raise ValueError("IP lookup did not return a public IPv4 address")
    return str(address)


def update_rule(operation):
    rule_name = f"rachunki-gha-{os.environ['GITHUB_RUN_ID']}-{os.environ['GITHUB_RUN_ATTEMPT']}"
    command = [
        "az", "sql", "server", "firewall-rule", "create" if operation == "open" else "delete",
        "--resource-group", os.environ["AZURE_SQL_RESOURCE_GROUP"],
        "--server", os.environ["AZURE_SQL_SERVER"],
        "--name", rule_name, "--only-show-errors", "--output", "none",
    ]
    if operation == "open":
        address = runner_ipv4()
        command.extend(["--start-ip-address", address, "--end-ip-address", address])
    run(command, check=True, timeout=60)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("open", "close"))
    update_rule(parser.parse_args().operation)
