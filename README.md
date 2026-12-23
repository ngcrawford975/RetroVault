# RetroVault — private Docker ROM library + TV browser player

## What it does
- Docker-hosted password-protected library with ROM uploads, search, launch and delete.
- Stores ROMs persistently under `./roms/<system>/` on your Linux host.
- Serves ROMs over your LAN to an EmulatorJS player running **inside the TV/streaming device browser**.
- Supports browser-recognized Bluetooth gamepads paired **to the TV or streaming device**, not the server.

**This is not server-side video streaming.** Your server hosts the app and ROMs; the TV/streaming box runs the emulator. If your TV browser lacks WebAssembly, gamepad API, adequate performance, or cannot navigate the interface, use a Google TV/Android TV box or mini PC with a modern browser. TV compatibility is NOT guaranteed. EmulatorJS runtime assets load from its public CDN and therefore need internet access. Save states are generally browser-local, not stored in RetroVault's ROM folder.

## Install on your Linux server
1. Extract this ZIP, then `cd RetroVault`.
2. `cp .env.example .env`
3. Generate a strong secret with `openssl rand -hex 32`; paste it as SECRET_KEY in `.env`. Replace RETROVAULT_PASSWORD with a strong unique password. Avoid `#` and `$` in password unless properly quoted/escaped for Compose.
4. `docker compose up -d --build`
5. On your PC visit `http://SERVER_LAN_IP:8088`, sign in and upload a legally obtained ROM.
6. Pair a Bluetooth controller with your TV or streaming box in its Bluetooth settings. On its browser, visit `http://SERVER_LAN_IP:8088`, sign in, select a game and press Play. The first gamepad button press may be needed for browser detection.

To stop: `docker compose down`. ROMs survive. To back up: copy `roms/` and `.env` securely.

## Known limits
- **Do not expose port 8088 to the public internet.** HTTP login is not encrypted. For remote access use a private VPN or HTTPS reverse proxy with additional authentication.
- Some arcade ROM ZIPs need a matching FBNeo core/ROM set. BIOS and multi-file CD systems may need additional configuration. PlayStation `.cue` referencing separate `.bin` files is not reliably supported through the single-file launcher; use supported single-file formats when possible.
- Max upload 512 MB by default. Files with unsafe names or unsupported extensions are rejected; rename files to simple ASCII names before upload.
- EmulatorJS is a separate GPL-licensed project. RetroVault uses its CDN and does not bundle it. See https://emulatorjs.org/docs/embed/ and https://emulatorjs.org/docs/systems/arcade/.
- Not tested against your actual server, television, or controller. Verify with a small legally obtained NES ROM first.
