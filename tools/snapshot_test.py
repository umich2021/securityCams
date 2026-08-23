#!/usr/bin/env python3
"""Grab one frame from each camera's RTSP stream to confirm the connection works.

Run get_stream_uri.py first and paste the printed rtsp_uri values into
config.yaml under each camera's `rtsp_uri` key, then run this script.

Usage:
    python tools/snapshot_test.py
"""
from pathlib import Path

import cv2
import yaml

CONFIG_PATH = Path(__file__).resolve().parent.parent / "config.yaml"
OUTPUT_DIR = Path(__file__).resolve().parent.parent / "snapshots"


def snapshot(cam_cfg: dict) -> None:
    name = cam_cfg["name"]
    rtsp_uri = cam_cfg.get("rtsp_uri")
    if not rtsp_uri:
        print(f"[{name}] SKIPPED: no rtsp_uri set in config.yaml (run get_stream_uri.py first)")
        return

    cap = cv2.VideoCapture(rtsp_uri)
    ok, frame = cap.read()
    cap.release()

    if not ok:
        print(f"[{name}] FAILED: could not read a frame from {rtsp_uri}")
        return

    OUTPUT_DIR.mkdir(exist_ok=True)
    out_path = OUTPUT_DIR / f"{name}.jpg"
    cv2.imwrite(str(out_path), frame)
    print(f"[{name}] OK -> {out_path}")


def main() -> None:
    if not CONFIG_PATH.exists():
        raise SystemExit(f"Missing {CONFIG_PATH}. Copy config.example.yaml to config.yaml and fill it in first.")

    config = yaml.safe_load(CONFIG_PATH.read_text())
    for cam_cfg in config["cameras"]:
        snapshot(cam_cfg)


if __name__ == "__main__":
    main()
