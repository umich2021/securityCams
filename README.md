# securityCams

Connecting EVERSECU 2K WiFi cameras (4-pack) to local software via ONVIF/RTSP.

See [QA.md](QA.md) for the setup info I still need from you.

## Setup

1. **Enable ONVIF on each camera** (one-time, per camera): O-KAM Pro app -> open camera ->
   Settings -> Device Settings -> Plaintext Password settings -> enable "Enable clear text
   password" -> set a password. (Some firmware labels this "Onvif setting" instead.)
   Username stays `admin`.

2. **Install dependencies**

   ```
   pip install -r requirements.txt
   ```

3. **Find the cameras' IPs** (skip if you already know them, e.g. from your router's
   client list):

   ```
   python tools/discover.py
   ```

4. **Configure**

   ```
   cp config.example.yaml config.yaml
   ```

   Fill in each camera's `host` and the ONVIF `password` you set in step 1.

5. **Get the real RTSP stream URIs**

   ```
   python tools/get_stream_uri.py
   ```

   Copy the printed `rtsp_uri` for each camera's main profile back into `config.yaml`
   as `rtsp_uri: <value>`.

6. **Verify the connection**

   ```
   python tools/snapshot_test.py
   ```

   Saves one frame per camera to `snapshots/`.

## Getting it live on the web

Decision made: build a custom **public web app** (not an existing NVR), starting with just
live viewing (no recording/alerts yet). Stack: **MediaMTX** to convert RTSP to browser-playable
WebRTC/HLS, **Cloudflare Tunnel + Access** to publish it at a real URL with a login gate,
no router port-forwarding.

7. **Install MediaMTX** on the machine that will run 24/7 at home (download the binary for
   your OS from https://github.com/bluenviron/mediamtx/releases — no other install needed).

8. **Generate its config from your camera list**

   ```
   python tools/generate_mediamtx_config.py
   ```

9. **Run MediaMTX** (`./mediamtx` pointing at the generated `mediamtx.yml`), then confirm you
   can view each stream locally at `http://localhost:8888/<camera-name>`.

10. **Publish it** via Cloudflare Tunnel (`cloudflared`) with Cloudflare Access in front for
    login. This step needs a couple of things from you first — see `QA.md`.
