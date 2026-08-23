# Questions for you — EVERSECU RTSP/ONVIF setup

I identified the camera from your link: **EVERSECU 2K Magnetic Security Camera (4-pack)**,
listing confirms RTSP & ONVIF support, controlled/provisioned via the **O-KAM Pro** app
(I said "CloudEdge" earlier — wrong app, corrected now. O-KAM Pro is the one on your box/manual).

I can't finish the integration myself because it requires things only you can do:
physically enabling ONVIF on each camera via the phone app, and telling me your network
layout. Answer what you can below (edit this file or just reply in chat) and I'll wire up
the actual connection code.

## 1. Have you enabled ONVIF on the cameras yet?

Each camera needs this turned on individually, in the **O-KAM Pro** app:
open the camera → **Settings → Device Settings → Plaintext Password settings** → enable
**"Enable clear text password"** → set a password. (Some firmware versions label this menu
"Onvif setting" instead — same thing, look for whichever one appears.)
Username stays `admin`.

- [ ] Not done yet — want a step-by-step walkthrough?
- [ ] Done for some/all cameras — what password did you set (or want to set)? (can be the same for all 4)

## 2. Network setup

- Are all 4 cameras on the same LAN/WiFi as the machine that will run the security software?
- Do you want me to help you **set static IP / DHCP reservations** for the 4 cameras on your
  router, so their addresses don't change? (Recommended — otherwise streams break whenever
  a camera's DHCP lease renews.)
- If you already know them: what are the 4 cameras' local IPs (e.g. `192.168.1.101-104`)?
  If not, I can add an ONVIF discovery script that finds them automatically — just confirm
  the machine running the software is on the same subnet.

## 3. What is "your own security software"? — DECIDED

You chose: **custom-built public web app**, starting with just getting the 4 streams
connected and viewable (no recording/alerts yet — add those later).

Plan: **MediaMTX** (RTSP -> WebRTC/HLS, runs at home) + **Cloudflare Tunnel/Access**
(publishes it at a real `https://` URL with a login gate, no VPN app needed on your end,
no router port-forwarding). Scaffolded in `tools/generate_mediamtx_config.py` — see README
step 7 onward.

Two things I still need for the Cloudflare Tunnel part specifically:

- **Do you own a domain name** (or want to buy one, ~$10-15/yr)? Cloudflare Tunnel + Access
  (the login gate) needs a domain added to a free Cloudflare account to give you a stable
  URL like `cams.yourdomain.com`. Without a domain, we can still get you a URL, but it'll be
  a random temporary one (`*.trycloudflare.com`) that changes every restart and **can't be
  put behind a login** — not something to leave running long-term for camera footage.
- **What machine at home will run 24/7?** (this PC, a NAS, a spare mini PC, a Raspberry Pi).
  This is what MediaMTX and the tunnel run on — it needs to stay on to view streams remotely.

## 4. Remote access — does the software have to be on your home WiFi?

Short answer: **for RTSP/ONVIF specifically, yes** — those are LAN protocols. The camera
serves its stream at its local IP (e.g. `rtsp://192.168.1.101:10554/...`); there's no
"cloud URL" for RTSP/ONVIF the way there is for the O-KAM Pro app's own remote-view feature
(that uses the manufacturer's P2P cloud service, which is separate and not something your
own software can plug into).

If you want your security software running **off your home network** (a cloud VM, a laptop
away from home, etc.) and still reach these cameras via real RTSP/ONVIF, your options are:

- **Run the software on a machine at home** (PC, NAS, Raspberry Pi) — simplest, no exposure.
- **VPN into your home network** (e.g. Tailscale, WireGuard) from wherever the software runs
  — this makes the remote machine act like it's on the LAN, so RTSP/ONVIF just work. This is
  what I'd recommend if remote access matters to you.
- **Port-forward RTSP straight to the internet** — technically possible, but I'd strongly
  advise against it: RTSP has no built-in encryption and cameras like these get scanned/
  botnetted constantly when exposed directly. Don't do this.

So: **where do you want the security software to actually run** — a machine at home, or
somewhere remote (which would mean setting up a VPN)?

## 5. "Compatible with all software?"

Not literally all — but RTSP and ONVIF are open standards, so it works with **any software
that speaks RTSP or ONVIF**, which is most real NVR/security software (Frigate, Blue Iris,
Shinobi, ZoneMinder, Synology Surveillance Station, Agent DVR, OpenCV/ffmpeg-based custom
code, etc. — see question 3 above). It will **not** work with software that only supports a
specific vendor's proprietary cloud API — but that's not a concern here since you're going
the RTSP/ONVIF route specifically.

## 6. Credentials handling

Camera RTSP/ONVIF credentials will need to live in a config file. I'll set it up as a
git-ignored `config.yaml` / `.env` so passwords never get committed — just confirm that's fine.

---

### What I've done in the meantime

I scaffolded `tools/` with an ONVIF discovery script and an RTSP snapshot/stream test script,
plus a `config.example.yaml`. Once you give me camera IPs + the ONVIF password, I can wire in
real values and verify a live stream connects.
