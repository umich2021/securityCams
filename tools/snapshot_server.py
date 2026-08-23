#!/usr/bin/env python3
"""Small HTTP API so code (not just a browser) can pull a frame from a camera.

GET /snapshot/<camera_name> -> current frame as JPEG

Each camera gets one persistent RTSP connection, read continuously in a
background thread, so /snapshot just returns whatever the latest frame
already is -- no per-request reconnect/warm-up delay. That matters for
catching short-lived events (a few seconds), not just slow polling.

Usage:
    python tools/snapshot_server.py
"""
import threading
import time
from pathlib import Path

import cv2
import requests
import yaml
from flask import Flask, Response, abort, render_template, request, stream_with_context

CONFIG_PATH = Path(__file__).resolve().parent.parent / "config.yaml"
MEDIAMTX_HLS_BASE = "http://127.0.0.1:8888"
RECONNECT_DELAY_SECONDS = 2

app = Flask(__name__)
_streams: dict[str, "CameraStream"] = {}


class CameraStream:
    """Keeps one RTSP connection open per camera and always has the latest frame ready."""

    def __init__(self, name: str, rtsp_uri: str):
        self.name = name
        self.rtsp_uri = rtsp_uri
        self._lock = threading.Lock()
        self._latest_frame = None
        self._running = True
        self._thread = threading.Thread(target=self._reader_loop, daemon=True)
        self._thread.start()

    def _reader_loop(self) -> None:
        while self._running:
            cap = cv2.VideoCapture(self.rtsp_uri)
            if not cap.isOpened():
                time.sleep(RECONNECT_DELAY_SECONDS)
                continue

            while self._running:
                ok, frame = cap.read()
                if not ok:
                    break  # connection dropped -- fall through and reconnect
                with self._lock:
                    self._latest_frame = frame

            cap.release()
            time.sleep(RECONNECT_DELAY_SECONDS)

    def get_jpeg(self) -> bytes | None:
        with self._lock:
            frame = self._latest_frame
        if frame is None:
            return None
        ok, buf = cv2.imencode(".jpg", frame)
        return buf.tobytes() if ok else None


def load_cameras() -> dict[str, dict]:
    config = yaml.safe_load(CONFIG_PATH.read_text())
    return {c["name"]: c for c in config["cameras"]}


@app.route("/")
def dashboard():
    return render_template("dashboard.html", cameras=list(_streams))


@app.route("/snapshot/<camera_name>")
def snapshot(camera_name: str):
    stream = _streams.get(camera_name)
    if not stream:
        abort(404, f"Unknown camera '{camera_name}'. Known: {list(_streams)}")

    jpeg = stream.get_jpeg()
    if jpeg is None:
        abort(503, f"No frame available yet for '{camera_name}' (still connecting?)")

    return Response(jpeg, mimetype="image/jpeg")


@app.route("/hls/<path:subpath>")
def hls_proxy(subpath: str):
    url = f"{MEDIAMTX_HLS_BASE}/{subpath}"
    if request.query_string:
        url = f"{url}?{request.query_string.decode()}"
    upstream = requests.get(url, stream=True, timeout=10)
    return Response(
        stream_with_context(upstream.iter_content(chunk_size=8192)),
        status=upstream.status_code,
        content_type=upstream.headers.get("Content-Type"),
    )


@app.route("/cameras")
def list_cameras():
    return {
        "cameras": [
            {
                "name": name,
                "snapshot": f"/snapshot/{name}",
                "hls": f"/hls/{name}/index.m3u8",
            }
            for name in _streams
        ]
    }


if __name__ == "__main__":
    cameras = load_cameras()
    for name, cam in cameras.items():
        _streams[name] = CameraStream(name, cam["rtsp_uri"])
    print(f"Cameras available: {list(_streams)}")

    app.run(host="0.0.0.0", port=8890, threaded=True)
