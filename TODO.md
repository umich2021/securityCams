# TODO — things only you can do

Everything below is stuff I can't do for you (physical setup, your app, your router, your
accounts). Once you knock these out (or answer the open questions), tell me and I'll wire up
the actual code/config for each step. Background/reasoning for any of these is in `QA.md`.

## 1. One-time setup per camera (O-KAM Pro app) — DONE (all 4)

Confirmed working: RTSP is on **port 10554** (not 554/8000), URL pattern
`rtsp://admin:<password>@<camera-ip>:10554/tcp/av0_0`. All 4 cameras tested and
streaming real video as of 2026-08-22. You will not need to open the app again — everything
else uses your own software.

## 2. Find/fix camera IP addresses — DONE

IPs: `192.168.4.20`, `.29`, `.30`, `.31` (cam1-4). Reserved via the eero app so they won't
change.

## 3. Pick the always-on host machine — DEFERRED, not blocking

This is only needed for the *final* remote-access setup (open a URL anytime, from anywhere).
For now, testing/development just runs on this PC whenever it's on — no decision needed yet.
Come back to this once local streaming is working and you're ready to make it persistent.
Options discussed: this PC (if it ends up always on), an old Android via Termux (fine to
prototype with, fiddlier long-term), or a Raspberry Pi (~$50-100, most reliable, purpose-built).

## 4. Confirm domain DNS setup

You have `projects.jimsonyang.com` — we'd use e.g. `cams.projects.jimsonyang.com`.

- [ ] Check: is `jimsonyang.com` already using **Cloudflare** as its DNS/nameservers? (Look in
      whatever registrar/dashboard you manage it from.)
  - If **yes** → nothing else needed here, we can create the subdomain directly in Cloudflare.
  - If **no** → we'll either move the domain's DNS to Cloudflare (free), or delegate just the
    `cams.projects` subdomain to Cloudflare via an NS record (leaves the rest of your DNS
    untouched). Let me know which you'd prefer once we get here.


## 5. Next up (in progress)

Local RTSP is confirmed working end to end (see `snapshots/`). Next: get MediaMTX running so
the streams are viewable in a browser on your own network — no action needed from you yet,
I'll drive this and flag anything I need.

Later, once that's solid: pick the host device (#3) and confirm Cloudflare DNS (#4) so we can
publish to `cams.projects.jimsonyang.com`.
