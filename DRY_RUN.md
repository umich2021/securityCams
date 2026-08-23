# Hotspot dry run — single camera

Goal: prove the "switch network -> reconfigure everything" flow works, with
low stakes, before doing it for real with all 4 cameras at the coworking
space. Only touch **cam1** here — cam2-4 stay on home WiFi the whole time
and should keep streaming normally throughout, as a sanity check that the
process doesn't break the cameras you don't touch.

## Before you start

- [ ] Turn on your phone hotspot, note the SSID/password
- [ ] Confirm it's a different SSID than home WiFi (so it's obvious which
      network cam1 lands on)
- [ ] Note cam1's current IP so you can tell it changed: `192.168.4.20`

## Steps

1. **Switch cam1's WiFi to the hotspot**
   O-KAM Pro app -> cam1 -> Settings -> Network/WiFi settings -> select the
   hotspot SSID -> enter password. This is a different setting than the
   ONVIF toggle from the original setup.
   - [ ] App shows cam1 back online (may take up to a minute)

2. **Join the laptop to the hotspot too**
   - [ ] Laptop's WiFi shows connected to the hotspot, not home WiFi

3. **Find cam1's new IP**
   ```
   python tools/discover.py
   ```
   - [ ] cam1 shows up with a new IP, not `192.168.4.20`, in the hotspot's
         subnet (e.g. `172.20.10.x` on iPhone)
   - [ ] discover.py finds it without hanging/timing out — if it does hang,
         that's a sign ONVIF multicast discovery behaves differently on a
         phone hotspot; worth knowing now, not at the coworking space

4. **Update config.yaml**
   - Change cam1's `host` to the new IP
   - [ ] Leave cam2/cam3/cam4 untouched — they're still on home WiFi

5. **Reconfirm the RTSP URI**
   ```
   python tools/get_stream_uri.py
   ```
   - [ ] Returns a valid `rtsp_uri` for cam1 (port should still be `10554`,
         but confirm rather than assume)
   - Paste it back into `config.yaml` as `rtsp_uri` for cam1

6. **Regenerate + restart mediamtx**
   ```
   python tools/generate_mediamtx_config.py
   ```
   Restart mediamtx so it picks up the regenerated `mediamtx.yml`.
   - [ ] mediamtx starts with no errors
   - [ ] cam2/cam3/cam4 are still streaming (confirms the regen didn't
         disturb the cameras that didn't move)

7. **Confirm cam1's stream**
   Open the dashboard (`http://localhost:8890`).
   - [ ] cam1's tile shows live video, not black/"stream error"
   - [ ] `GET /snapshot/cam1` returns a real frame

8. **(optional) Confirm remote viewing over the hotspot's own internet**
   Check `cloudflared.log` for the current tunnel URL (it changes on every
   `cloudflared` restart — see caveat in prior notes).
   - [ ] Load that URL on your phone over **cellular data**, WiFi off (not
         connected to your own hotspot) — the closest simulation of a
         genuinely separate device at the coworking space
   - [ ] cam1 loads there too

## Revert cam1 back to home WiFi when done

- [ ] O-KAM Pro app -> cam1 -> switch WiFi back to the home SSID
- [ ] Confirm it reconnects on `192.168.4.20` (should be automatic — DHCP
      reservation via eero)
- [ ] Re-run `discover.py` / update `config.yaml` back to the home IP if it
      doesn't
- [ ] Regenerate `mediamtx.yml` and restart mediamtx once more so it's back
      to the normal 4-camera home setup

## What to watch for

- **All boxes checked** -> the reconfigure workflow is proven; doing it for
  all 4 cameras at the coworking space is just repeating step 1 and 3-6
  four times.
- **discover.py can't find cam1 once it's on the hotspot** -> ONVIF
  multicast discovery may be blocked or behave differently on phone
  hotspots. Would need to find the IP another way (phone's connected-
  devices list, if it has one) instead of relying on `discover.py` — and
  that'd apply to all 4 cameras, not just cam1.
- **Stream works on localhost but not through cloudflared/phone-on-
  cellular** -> worth digging into separately; `cloudflared` only makes
  outbound connections so this shouldn't depend on the hotspot accepting
  inbound traffic, but confirm rather than assume.
