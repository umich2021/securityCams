#!/usr/bin/env python3
"""Fetch the real RTSP stream URI(s) from each camera via ONVIF.

This is the reliable way to get the RTSP URL -- EVERSECU's exact path
varies by firmware, so asking the camera directly (via ONVIF's
GetStreamUri) beats guessing.

Requires config.yaml (copy config.example.yaml and fill in real values).

Usage:
    python tools/get_stream_uri.py
"""
from pathlib import Path

import yaml
from onvif import ONVIFCamera

CONFIG_PATH = Path(__file__).resolve().parent.parent / "config.yaml"


def get_stream_uri(cam_cfg: dict) -> None:
    name = cam_cfg["name"]
    try:
        cam = ONVIFCamera(
            cam_cfg["host"],
            cam_cfg["onvif_port"],
            cam_cfg["username"],
            cam_cfg["password"],
        )
        media = cam.create_media_service()
        profiles = media.GetProfiles()

        print(f"[{name}] {cam_cfg['host']}:{cam_cfg['onvif_port']} -- {len(profiles)} profile(s)")
        for profile in profiles:
            req = media.create_type("GetStreamUri")
            req.ProfileToken = profile.token
            req.StreamSetup = {
                "Stream": "RTP-Unicast",
                "Transport": {"Protocol": "RTSP"},
            }
            uri = media.GetStreamUri(req).Uri
            print(f"  profile={profile.Name!r} rtsp_uri={uri}")
    except Exception as exc:  # noqa: BLE001 - report per-camera failures without stopping the batch
        print(f"[{name}] FAILED: {exc}")


def main() -> None:
    if not CONFIG_PATH.exists():
        raise SystemExit(f"Missing {CONFIG_PATH}. Copy config.example.yaml to config.yaml and fill it in first.")

    config = yaml.safe_load(CONFIG_PATH.read_text())
    for cam_cfg in config["cameras"]:
        get_stream_uri(cam_cfg)


if __name__ == "__main__":
    main()
