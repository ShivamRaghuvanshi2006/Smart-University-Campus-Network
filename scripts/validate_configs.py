#!/usr/bin/env python3
"""Validate the exported Cisco running-configs in this repository.

This is a text-level consistency check, not a Packet Tracer simulation.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIGS = ROOT / "Configurations"

VLANS = {
    10: ("Administration", "192.168.10.1"),
    20: ("Library", "192.168.20.1"),
    30: ("Faculty", "192.168.30.1"),
    40: ("Computer Lab", "192.168.40.1"),
    50: ("Hostel", "192.168.50.1"),
    100: ("Servers", "192.168.100.1"),
}
ALL_VLANS = "10,20,30,40,50,100"
ACCESS_SWITCHES = {
    "Administration-Switch.txt": 10,
    "Library-Switch.txt": 20,
    "Faculty-Switch.txt": 30,
    "ComputerLab-Switch.txt": 40,
    "Hostel-Switch.txt": 50,
}
SWITCHES = [*ACCESS_SWITCHES, "Distribution-Switch.txt"]
ROUTERS = ["Core-Router.txt", "Edge-Router.txt"]


def read(name: str) -> str:
    return (CONFIGS / name).read_text(encoding="utf-8")


def check(condition: bool, message: str, errors: list[str]) -> None:
    if not condition:
        errors.append(message)


def main() -> int:
    errors: list[str] = []
    for name in [*SWITCHES, *ROUTERS]:
        path = CONFIGS / name
        if not path.is_file():
            errors.append(f"missing configuration file: Configurations/{name}")
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1

    for name, vlan in ACCESS_SWITCHES.items():
        text = read(name)
        check(
            re.search(rf"^\s*switchport access vlan {vlan}\s*$", text, re.M) is not None,
            f"{name}: missing access ports in VLAN {vlan}",
            errors,
        )
        check(
            f"switchport trunk allowed vlan {ALL_VLANS}" in text,
            f"{name}: trunk uplink must allow VLANs {ALL_VLANS}",
            errors,
        )
        check(
            "switchport mode trunk" in text,
            f"{name}: missing trunk uplink",
            errors,
        )

    distribution = read("Distribution-Switch.txt")
    check(
        distribution.count(f"switchport trunk allowed vlan {ALL_VLANS}") >= 2,
        "Distribution-Switch.txt: expected multiple trunks allowing all VLANs",
        errors,
    )

    core = read("Core-Router.txt")
    for vlan, (_, gateway) in VLANS.items():
        check(
            re.search(rf"^\s*encapsulation dot1Q {vlan}\s*$", core, re.M) is not None,
            f"Core-Router.txt: missing 802.1Q subinterface for VLAN {vlan}",
            errors,
        )
        check(
            f"ip address {gateway} 255.255.255.0" in core,
            f"Core-Router.txt: missing gateway {gateway} for VLAN {vlan}",
            errors,
        )
    check(
        core.count("ip helper-address 192.168.100.2") >= 5,
        "Core-Router.txt: expected DHCP helper addresses on user VLANs",
        errors,
    )
    check(
        "ip address 192.168.100.1 255.255.255.0" in core,
        "Core-Router.txt: missing server VLAN gateway",
        errors,
    )
    check("ip access-group 140 in" in core and "ip access-group 150 in" in core, "Core-Router.txt: missing ACL bindings", errors)
    check(
        "access-list 140 deny ip 192.168.40.0 0.0.0.255 192.168.10.0 0.0.0.255" in core
        and "access-list 150 deny ip 192.168.50.0 0.0.0.255 192.168.10.0 0.0.0.255" in core,
        "Core-Router.txt: missing Lab/Hostel to Administration ACL denies",
        errors,
    )
    check(
        core.count("access-list 140 permit ip any any") >= 1
        and core.count("access-list 150 permit ip any any") >= 1,
        "Core-Router.txt: ACLs must permit remaining traffic",
        errors,
    )
    check("ip address 10.0.0.1 255.255.255.252" in core, "Core-Router.txt: missing transit link address", errors)
    check("ip route 0.0.0.0 0.0.0.0 10.0.0.2" in core, "Core-Router.txt: missing default route", errors)

    edge = read("Edge-Router.txt")
    check("ip address 10.0.0.2 255.255.255.252" in edge, "Edge-Router.txt: missing transit link address", errors)
    for vlan, (_, gateway) in VLANS.items():
        network = gateway.rsplit(".", 1)[0] + ".0"
        check(
            f"ip route {network} 255.255.255.0 10.0.0.1" in edge,
            f"Edge-Router.txt: missing static route for {network}/24",
            errors,
        )

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    check("\ufffd" not in readme, "README.md: contains replacement characters (mojibake)", errors)

    if errors:
        print("Configuration validation failed:", file=sys.stderr)
        for error in errors:
            print(f"  - {error}", file=sys.stderr)
        return 1

    print(f"Validated {len(SWITCHES)} switches and {len(ROUTERS)} routers.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
