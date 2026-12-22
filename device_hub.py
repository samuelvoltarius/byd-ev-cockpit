"""Opt-in LAN device discovery for the Cockpit (read-only, only after a click).

Supported identification: Home Assistant, evcc, go-eCharger (API v2), Shelly Gen2/3 (RPC).
Devices configured behind evcc remain manufacturer-independent.
"""
from __future__ import annotations
import concurrent.futures
import json
import socket
from network_safety import open_lan_url, private_ipv4, private_ipv4_network

MAX_TARGETS = 254
_TIMEOUT = 0.6


def lan_address(value):
    return private_ipv4(value, "Device IP")


def automatic_lan_network(address=None):
    """Return a safe /24 around this computer's active private LAN address."""
    if address is None:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            # UDP connect selects the active interface without sending application data.
            sock.connect(("192.0.2.1", 9))
            address = sock.getsockname()[0]
        finally:
            sock.close()
    address = private_ipv4(address, "Local network address")
    return str(private_ipv4_network(f"{address}/24", max_addresses=256))


def probe(ip, timeout=_TIMEOUT):
    ip = lan_address(ip)
    for vendor, port, path in (
        ("Home Assistant", 8123, "/"),
        ("evcc", 7070, "/api/state"),
        ("evcc", 80, "/api/state"),
        ("go-e", 80, "/api/status?filter=car,pha,nrg"),
        ("Shelly", 80, "/rpc/Shelly.GetDeviceInfo"),
    ):
        try:
            with open_lan_url(f"http://{ip}:{port}{path}", timeout=timeout) as response:
                if response.status != 200:
                    continue
                data = response.read(8193)
            if vendor == "Home Assistant":
                if b"Home Assistant" in data[:8192] or b"home-assistant" in data[:8192].lower():
                    return {"ip": ip, "port": port, "vendor": vendor,
                            "model": "local server", "online": True}
                continue
            if len(data) > 8192:
                continue
            payload = json.loads(data)
            if not isinstance(payload, dict):
                continue
            if vendor == "evcc":
                state = payload.get("result", payload)
                if not isinstance(state, dict) or not ({"loadpoints", "vehicles"} & state.keys()):
                    continue
                return {"ip": ip, "port": port, "vendor": vendor,
                        "model": str(state.get("version") or "energy backend"), "online": True}
            if vendor == "go-e" and not any(k in payload for k in ("car", "pha", "nrg")):
                continue
            if vendor == "Shelly" and not ("model" in payload and "id" in payload):
                continue
            return {"ip": ip, "port": port, "vendor": vendor, "model": str(payload.get("model", "")),
                    "online": True}
        except (OSError, ValueError, json.JSONDecodeError, TimeoutError):
            continue
    return {"ip": ip, "vendor": "Unknown", "online": False}


def discover(cidr):
    network = private_ipv4_network(cidr, max_addresses=256)
    targets = [str(ip) for ip in network.hosts()]
    if len(targets) > MAX_TARGETS:
        raise ValueError("Too many hosts")
    with concurrent.futures.ThreadPoolExecutor(max_workers=32) as pool:
        return [item for item in pool.map(probe, targets) if item["online"]]
