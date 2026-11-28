"""
Central configuration for Build Your Career.

Loads settings from a local ".env" file (development) and/or real
environment variables (production). Real environment variables always
win over the .env file, so a hosting provider's settings are never
overridden by a stray local file.

No secret is hardcoded here and none is generated on startup.
"""
import os
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:  # python-dotenv missing: fail with a clear message
    load_dotenv = None

BASE_DIR = Path(__file__).resolve().parent
ENV_FILE = BASE_DIR / ".env"

if ENV_FILE.exists():
    if load_dotenv is None:
        raise RuntimeError(
            "A .env file exists but python-dotenv is not installed. "
            "Run: pip install -r requirements.txt"
        )
    # override=False -> real environment variables take priority
    load_dotenv(ENV_FILE, override=False, encoding="utf-8-sig")


def _clean(name):
    value = os.environ.get(name)
    if value is None:
        return None
    value = value.strip()
    return value or None


def is_production():
    return (_clean("PRODUCTION") or "").lower() in ("true", "1", "yes")


SECRET_KEY = _clean("SECRET_KEY")
ORGANIZER_PASSWORD = _clean("ORGANIZER_PASSWORD")

# Public address of the site, used to build the QR code / joining links.
#   local test on phones : http://<your-laptop-LAN-IP>:5000
#   production           : https://your-real-domain.example
# Never hardcode this; it is the ONLY value that changes between local and live.
BASE_URL = (_clean("BASE_URL") or "").rstrip("/") or None

_PLACEHOLDERS = {"change-me", "changeme", "your-password-here", "password"}

_SETUP_HELP = (
    "\n\nOne-time setup:\n"
    "  1. Copy .env.example to a new file named .env\n"
    "       PowerShell:  Copy-Item .env.example .env\n"
    "  2. Open .env and set ORGANIZER_PASSWORD and SECRET_KEY.\n"
    "       Generate a SECRET_KEY with:\n"
    "       python -c \"import secrets; print(secrets.token_hex(32))\"\n"
    "  3. Start the app again. No PowerShell variables are needed.\n"
    "In production, set the same names as environment variables in the "
    "hosting dashboard instead of using a .env file.\n"
)


def validate():
    """Fail early, with actionable messages, if configuration is unsafe."""
    problems = []

    if not ORGANIZER_PASSWORD:
        problems.append("ORGANIZER_PASSWORD is not configured.")
    elif ORGANIZER_PASSWORD.lower() in _PLACEHOLDERS:
        problems.append("ORGANIZER_PASSWORD is still a placeholder value.")
    elif is_production() and len(ORGANIZER_PASSWORD) < 10:
        problems.append("ORGANIZER_PASSWORD must be at least 10 characters in production.")

    if not SECRET_KEY:
        # A random key would silently log everyone out on every restart,
        # so a stable SECRET_KEY is required in every environment.
        problems.append("SECRET_KEY is not configured (it must stay the same across restarts).")
    elif SECRET_KEY.lower() in _PLACEHOLDERS or (is_production() and len(SECRET_KEY) < 32):
        problems.append("SECRET_KEY is a placeholder or too short (use at least 32 characters).")

    if BASE_URL:
        if not BASE_URL.lower().startswith(("http://", "https://")):
            problems.append("BASE_URL must start with http:// or https://")
        elif is_production():
            host = BASE_URL.split("://", 1)[1].split("/")[0].split(":")[0].lower()
            if not BASE_URL.lower().startswith("https://"):
                problems.append("BASE_URL must use https:// in production.")
            if host in ("localhost", "127.0.0.1", "0.0.0.0", "::1"):
                problems.append("BASE_URL cannot point to localhost in production.")
    elif is_production():
        problems.append("BASE_URL is required in production (your public https address).")

    if problems:
        raise RuntimeError("Configuration error: " + " ".join(problems) + _SETUP_HELP)


def lan_ip():
    """Best-effort LAN address of this computer (for testing QR codes on phones)."""
    import socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.connect(("10.255.255.255", 1))  # no packet is actually sent
        return sock.getsockname()[0]
    except OSError:
        return None
    finally:
        sock.close()


def is_local_url(url):
    """True when the URL's host cannot be opened from another device."""
    if not url:
        return True
    host = url.split("://", 1)[-1].split("/")[0].split(":")[0].lower()
    return host in ("localhost", "127.0.0.1", "0.0.0.0", "::1")
