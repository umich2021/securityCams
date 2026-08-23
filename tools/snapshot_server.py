#!/usr/bin/env python3
"""Small HTTP API so code (not just a browser) can pull a frame from a camera.

GET /snapshot/<camera_name> -> current frame as JPEG

This is what gets exposed through the Cloudflare Tunnel alongside MediaMTX's
video pages, so a script hitting https://<your-domain>/api/snapshot/cam1
gets a live frame back. Auth is handled by Cloudflare Access in front of
this, not by this script.

Usage:
    python tools/snapshot_server.py
"""
from pathlib import Path

import cv2
import requests
import yaml
from flask import Flask, Response, abort, render_template, stream_with_context

CONFIG_PATH = Path(__file__).resolve().parent.parent / "config.yaml"
MEDIAMTX_HLS_BASE = "http://127.0.0.1:8888"

app = Flask(__name__)
_cameras: dict[str, dict] = {}


def load_cameras() -> dict[str, dict]:
    config = yaml.safe_load(CONFIG_PATH.read_text())
    return {c["name"]: c for c in config["cameras"]}


@app.route("/")
def dashboard():
    return render_template("dashboard.html", cameras=list(_cameras))


@app.route("/snapshot/<camera_name>")
def snapshot(camera_name: str):
    cam = _cameras.get(camera_name)
    if not cam:
        abort(404, f"Unknown camera '{camera_name}'. Known: {list(_cameras)}")

    cap = cv2.VideoCapture(cam["rtsp_uri"])
    ok, frame = cap.read()
    cap.release()

    if not ok:
        abort(502, f"Could not read a frame from '{camera_name}'")

    ok, buf = cv2.imencode(".jpg", frame)
    if not ok:
        abort(500, "Failed to encode frame as JPEG")

    return Response(buf.tobytes(), mimetype="image/jpeg")


@app.route("/hls/<path:subpath>")
def hls_proxy(subpath: str):
    upstream = requests.get(f"{MEDIAMTX_HLS_BASE}/{subpath}", stream=True, timeout=10)
    return Response(
        stream_with_context(upstream.iter_content(chunk_size=8192)),
        status=upstream.status_code,
        content_type=upstream.headers.get("Content-Type"),
    )


@app.route("/cameras")
def list_cameras():
    return {"cameras": list(_cameras)}


if __name__ == "__main__":
    _cameras = load_cameras()
    print(f"Cameras available: {list(_cameras)}")
    app.run(host="0.0.0.0", port=8890)
