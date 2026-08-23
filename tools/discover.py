#!/usr/bin/env python3
"""WS-Discovery scan for ONVIF cameras on the local network.

Run this on a machine that's on the same LAN/subnet as the cameras
(WiFi and wired both work, as long as multicast isn't blocked).

Usage:
    python tools/discover.py
"""
from wsdiscovery.discovery import ThreadedWSDiscovery as WSDiscovery


def main() -> None:
    wsd = WSDiscovery()
    wsd.start()
    try:
        services = wsd.searchServices(timeout=5)
        onvif_services = [s for s in services if any("onvif" in t.getLocalname().lower() for t in s.getTypes())]

        if not onvif_services:
            print("No ONVIF devices found. Checklist:")
            print("  - Is ONVIF enabled on the camera (CloudEdge app -> Settings -> Onvif setting)?")
            print("  - Is this machine on the same LAN/subnet as the cameras?")
            print("  - Is multicast traffic blocked (VPN, client isolation on the router/AP)?")
            return

        for s in onvif_services:
            print("Found device:")
            print(f"  XAddrs: {s.getXAddrs()}")
            print(f"  Scopes: {[sc.getValue() for sc in s.getScopes()]}")
            print()
    finally:
        wsd.stop()


if __name__ == "__main__":
    main()
