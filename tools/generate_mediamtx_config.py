#!/usr/bin/env python3
"""Generate mediamtx.yml from config.yaml.

MediaMTX pulls each camera's RTSP stream and re-serves it as WebRTC/HLS
so any browser can view it, and is what we point the Cloudflare Tunnel at.

Requires config.yaml with rtsp_uri filled in per camera (run
get_stream_uri.py first if you haven't).

Usage:
    python tools/generate_mediamtx_config.py
"""
from pathlib import Path

import yaml

CONFIG_PATH = Path(__file__).resolve().parent.parent / "config.yaml"
OUTPUT_PATH = Path(__file__).resolve().parent.parent / "mediamtx.yml"


def main() -> None:
    if not CONFIG_PATH.exists():
        raise SystemExit(f"Missing {CONFIG_PATH}. Copy config.example.yaml to config.yaml and fill it in first.")

    config = yaml.safe_load(CONFIG_PATH.read_text())
    cameras = config["cameras"]

    missing = [c["name"] for c in cameras if not c.get("rtsp_uri")]
    if missing:
        raise SystemExit(
            f"These cameras are missing rtsp_uri in config.yaml: {missing}. "
            "Run tools/get_stream_uri.py and paste the results in first."
        )

    paths = {c["name"]: {"source": c["rtsp_uri"], "sourceOnDemand": False} for c in cameras}

    mediamtx_config = {
        # Local only by default -- the Cloudflare Tunnel is what exposes this,
        # not opening these ports on the router.
        "webrtcAddress": ":8889",
        "hlsAddress": ":8888",
        "paths": paths,
    }

    OUTPUT_PATH.write_text(yaml.safe_dump(mediamtx_config, sort_keys=False))
    print(f"Wrote {OUTPUT_PATH}")
    print("View streams locally (once mediamtx is running) at, e.g.:")
    for name in paths:
        print(f"  http://localhost:8889/{name}")


if __name__ == "__main__":
    main()
