# JXE Glory

Free Fire BR rank glory automation panel built with Python and aiohttp.

## Run

```bash
pip install -r requirements.txt
python3 app.py
```

The server listens on port `25573` by default. Set `PORT` to use another
port.

## Run on Android (Termux)

```bash
pkg install -y python clang
pip install -r requirements.txt
bash build_udp_fast.sh   # optional: native UDP speed-up
python3 app.py
```

Notes for Termux:

- `uvloop` does not build on Android and is not required; the app falls back
  to asyncio's default event loop automatically.
- The multi-process squad pool is disabled automatically on Android (POSIX
  semaphores are unreliable there). Everything runs in one asyncio process.
  Set `FORCE_SQUAD_POOL=1` to try the pool anyway.
- If the project lives on shared storage (`/storage/emulated/0`), scripts
  cannot be executed directly and native libraries cannot be loaded from
  there. Run scripts with `bash <script>`; `build_udp_fast.sh` installs the
  compiled `_udp_fast` module into the Python user site-packages instead.
- Grant storage access once with `termux-setup-storage` if you keep the
  project under `/sdcard` or `/storage/emulated/0`.
- Guest creation uses the phone's network directly. If Garena rate-limits
  your carrier IPv4 (`error_too_many_requests`), the app tries IPv6
  automatically. Force a family with `GUEST_GEN_IP_FAMILY=4` or `6`, or
  rotate IPs with a `guest_proxies.json` list (or the `GUEST_GEN_PROXIES`
  environment variable, comma-separated `ip:port` or `ip:port:user:pass`).

## Public API

The panel exposes two unauthenticated JSON endpoints:

```text
POST /api/v1/launch
GET  /api/v1/info
```

Launch body:

```json
{"guild_id":"1234567890","count":4,"region":"IND"}
```

Runtime JSON files contain local accounts, devices, tokens, and state. They
are intentionally ignored and must be supplied or generated on the host.
