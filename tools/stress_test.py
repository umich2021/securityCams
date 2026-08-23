#!/usr/bin/env python3
"""Sanity checks before relying on this camera setup: concurrent connections,
repeated connect/grab reliability, and short sustained-stream stability.

Usage:
    python tools/stress_test.py
"""
import time
from pathlib import Path

import cv2
import yaml

CONFIG_PATH = Path(__file__).resolve().parent.parent / "config.yaml"


def load_first_camera() -> dict:
    config = yaml.safe_load(CONFIG_PATH.read_text())
    return config["cameras"][0]


def test_concurrent(rtsp_uri: str, n: int = 3) -> None:
    print(f"\n=== Concurrent connections test ({n} at once) ===")
    caps = [cv2.VideoCapture(rtsp_uri) for _ in range(n)]
    for i, cap in enumerate(caps):
        ok, frame = cap.read()
        print(f"  connection {i+1}: opened={cap.isOpened()} frame_ok={ok}")
    for cap in caps:
        cap.release()


def test_repeated_connect(rtsp_uri: str, n: int = 15) -> None:
    print(f"\n=== Repeated connect/grab/disconnect test ({n}x) ===")
    successes = 0
    for i in range(n):
        cap = cv2.VideoCapture(rtsp_uri)
        ok, _ = cap.read()
        cap.release()
        successes += ok
        print(f"  attempt {i+1}: {'OK' if ok else 'FAILED'}")
    print(f"  -> {successes}/{n} succeeded")


def test_sustained(rtsp_uri: str, seconds: int = 90) -> None:
    print(f"\n=== Sustained connection test ({seconds}s) ===")
    cap = cv2.VideoCapture(rtsp_uri)
    start = time.time()
    frames = 0
    drops = 0
    last_ok = True
    while time.time() - start < seconds:
        ok, _ = cap.read()
        if ok:
            frames += 1
            if not last_ok:
                print(f"  [{time.time()-start:.0f}s] recovered")
        else:
            if last_ok:
                print(f"  [{time.time()-start:.0f}s] dropped a read")
            drops += 1
        last_ok = ok
        time.sleep(0.5)
    cap.release()
    print(f"  -> {frames} good reads, {drops} failed reads over {seconds}s")


def main() -> None:
    cam = load_first_camera()
    rtsp_uri = cam["rtsp_uri"]
    print(f"Testing against {cam['name']} ({rtsp_uri.split('@')[-1]})")

    test_concurrent(rtsp_uri)
    test_repeated_connect(rtsp_uri)
    test_sustained(rtsp_uri)


if __name__ == "__main__":
    main()
