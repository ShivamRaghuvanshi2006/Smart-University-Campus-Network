# Smart University Campus Network

![Cisco Packet Tracer](https://img.shields.io/badge/Cisco-Packet%20Tracer-blue)
![Course](https://img.shields.io/badge/Course-CSE--203L-orange)
![Project](https://img.shields.io/badge/Project-Networking-green)

A Cisco Packet Tracer lab project that designs a segmented university campus network with VLANs, router-on-a-stick inter-VLAN routing, DHCP, DNS, static routing, and extended ACLs.

> **Fork attribution:** This is a fork of [hashirali-pak/Smart-University-Campus-Network](https://github.com/hashirali-pak/Smart-University-Campus-Network), originally created by **Hashir Ali** for the CSE-203L Computer Communication & Networks Lab course. The original Packet Tracer file, screenshots, report, and configurations are preserved here.

## Network architecture

![Architecture](Images/Architecture.png)

The topology contains an internet edge router, a core router, a distribution switch, department access switches, a server VLAN, and end devices.

### VLAN plan

| VLAN | Department | Network | Default gateway |
|------|------------|---------|-----------------|
| 10 | Administration | 192.168.10.0/24 | 192.168.10.1 |
| 20 | Library | 192.168.20.0/24 | 192.168.20.1 |
| 30 | Faculty | 192.168.30.0/24 | 192.168.30.1 |
| 40 | Computer Lab | 192.168.40.0/24 | 192.168.40.1 |
| 50 | Hostel | 192.168.50.0/24 | 192.168.50.1 |
| 100 | Servers | 192.168.100.0/24 | 192.168.100.1 |

## What is configured

- **Access switches:** each department switch places its access ports in the matching VLAN and has a trunk uplink that carries VLANs 10, 20, 30, 40, 50, and 100.
- **Distribution switch:** trunks all six VLANs toward the core router and the access switches.
- **Core router:** `GigabitEthernet0/0` carries 802.1Q subinterfaces for all six VLANs with the gateways listed above. VLANs 10–50 use `ip helper-address 192.168.100.2` for DHCP relay. ACLs 140 and 150 block Computer Lab and Hostel traffic from reaching Administration, then permit other traffic.
- **Edge router:** connects to the core router over `10.0.0.0/30` and has static routes for all six campus networks via `10.0.0.1`.
- **Servers:** the server VLAN hosts the DHCP and DNS services referenced by the configurations.

## Repository layout

```text
Configurations/   Exported Cisco IOS running-configs for each router and switch
Documentation/    Project report (PDF and DOCX)
Images/           Architecture and topology diagrams
PacketTracer/     Smart University Campus Network.pkt
Screenshots/      Packet Tracer verification screenshots
scripts/          Configuration validation script
```

## Verification

The exported configurations are checked by a dependency-free Python script:

```bash
python scripts/validate_configs.py
```

The script verifies that every expected configuration file exists and that the VLANs, trunks, subinterfaces, IP helper addresses, ACLs, and static routes are present. It checks configuration text only; it does not open Packet Tracer. The original verification screenshots are in `Screenshots/`.

GitHub Actions runs the same check on pushes and pull requests.

## Background

This project was completed as a semester laboratory project for **CSE-203L Computer Communication & Networks Lab**. It demonstrates VLAN design, 802.1Q trunking, router-on-a-stick routing, DHCP relay, DNS, static routing, ACL-based security, and Cisco IOS configuration.

## License

MIT License. See [LICENSE](LICENSE). Original work by Hashir Ali.
