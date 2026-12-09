"""Write the .env for the public demo VM from your local .env (deploy/oracle).

    uv run python -m scripts.demo_env leadpilot-demo.duckdns.org   # -> .tmp/demo.env

Keeps your keys and generated secrets, and switches the settings that differ on the VM:
public HTTPS URL, demo caps, localhost admin URL, a fresh n8n API key, live writes.
Prints key names only, never values. Copy the result to the VM as ~/leadpilot/.env.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from scripts.envfile import ENV_PATH, ROOT

# Free Gemini tier: about 20 requests per model a day, 3 per lead (2026-11-27).
DEFAULT_DAILY_CAP = 5
DEFAULT_PER_IP_HOUR = 3
HOSTNAME = re.compile(r"[a-z0-9]([a-z0-9-]*[a-z0-9])?(\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)+")


def demo_settings(domain: str, daily_cap: int, per_ip_hour: int) -> dict[str, str]:
    return {
        "DEMO_DOMAIN": domain,
        "N8N_HOST": domain,
        "N8N_PROTOCOL": "https",
        "N8N_WEBHOOK_URL": f"https://{domain}/",
        # The admin scripts on the VM talk to n8n directly, not through Caddy.
        "N8N_HOST_PORT": "5678",
        "N8N_URL": "http://localhost:5678",
        # A new instance gets its own API key (the admin scripts create one).
        "N8N_API_KEY": "",
        "DEMO_MODE": "true",
        "DRY_RUN": "false",
        "EVAL_AUTO_APPROVE": "false",
        "DEMO_DAILY_LEAD_CAP": str(daily_cap),
        "DEMO_SUBMISSIONS_PER_IP_HOUR": str(per_ip_hour),
    }


def render(text: str, updates: dict[str, str]) -> str:
    lines = text.splitlines()
    seen: set[str] = set()
    for i, raw in enumerate(lines):
        key = raw.partition("=")[0].strip()
        if not raw.lstrip().startswith("#") and key in updates:
            lines[i] = f"{key}={updates[key]}"
            seen.add(key)
    missing = [k for k in updates if k not in seen]
    if missing:
        lines += ["", "# --- Public demo VM (scripts/demo_env.py) ---"]
        lines += [f"{k}={updates[k]}" for k in missing]
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("domain", help="public hostname of the VM, e.g. leadpilot-demo.duckdns.org")
    parser.add_argument("--daily-cap", type=int, default=DEFAULT_DAILY_CAP)
    parser.add_argument("--per-ip-hour", type=int, default=DEFAULT_PER_IP_HOUR)
    parser.add_argument("--out", type=Path, default=ROOT / ".tmp" / "demo.env")
    args = parser.parse_args()
    if not HOSTNAME.fullmatch(args.domain):
        sys.exit(f"not a hostname: {args.domain!r} (no scheme or path, e.g. demo.example.com)")
    if not ENV_PATH.exists():
        sys.exit("no .env here: run make setup and fill in your keys first")
    updates = demo_settings(args.domain, args.daily_cap, args.per_ip_hour)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(render(ENV_PATH.read_text(encoding="utf-8"), updates), encoding="utf-8")
    args.out.chmod(0o600)
    print(f"wrote {args.out} (set: {', '.join(updates)})")


if __name__ == "__main__":
    main()
