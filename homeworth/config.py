"""HomeWorth environment helpers. Missing keys keep the demo path working."""
from __future__ import annotations

import os


def env(name: str, default: str = "") -> str:
    return (os.environ.get(name) or default).strip()


def rentcast_api_key() -> str:
    return env("RENTCAST_API_KEY")


def rentcast_configured() -> bool:
    return bool(rentcast_api_key())


def google_maps_api_key() -> str:
    return env("GOOGLE_MAPS_API_KEY") or env("HOMEWORTH_GOOGLE_MAPS_API_KEY")


def google_street_view_api_key() -> str:
    """Server-side Street View key. Prefer a dedicated key, then the Maps key."""
    return env("GOOGLE_STREET_VIEW_API_KEY") or google_maps_api_key()


def resend_api_key() -> str:
    return env("RESEND_API_KEY")


def _parse_from_header(raw: str) -> tuple[str, str]:
    text = (raw or "").strip()
    if "<" in text and text.endswith(">"):
        name, _, rest = text.partition("<")
        address = rest[:-1].strip()
        return name.strip().strip('"'), address
    if "@" in text:
        return "", text
    return text, ""


def sending_address() -> str:
    """Mailbox used for HomeWorth mail. Display name is applied separately."""
    _name, address = _parse_from_header(from_email())
    return address or "hello@myhomeequitynow.com"


def advisor_sender_name() -> str:
    return env("HOMEWORTH_ADVISOR_NAME", "Zalman Chayo") or "Zalman Chayo"


def from_email() -> str:
    return env("HOMEWORTH_FROM_EMAIL", "HomeWorth <digest@home-engine.onrender.com>")


def homeowner_from_email() -> str:
    """Homeowner-facing From header: advisor name with the configured sending address."""
    return f"{advisor_sender_name()} <{sending_address()}>"


def mailbox_address(raw: str) -> str:
    """Bare email address from a From/Reply-To header value."""
    _name, address = _parse_from_header(raw)
    return (address or (raw or "").strip()).strip()


def reply_to(*, homeowner_facing: bool = False) -> str:
    """Reply-To mailbox. Explicit HOMEWORTH_REPLY_TO always wins.

    Homeowner mail defaults to the same-domain sending address so Gmail,
    Outlook, and Yahoo do not see a cross-domain Reply-To mismatch.
    """
    explicit = env("HOMEWORTH_REPLY_TO")
    if explicit:
        return mailbox_address(explicit) or explicit
    return sending_address()


def base_url() -> str:
    return env("HOMEWORTH_BASE_URL", "https://home-engine.onrender.com").rstrip("/")


def admin_token() -> str:
    return env("HOMEWORTH_ADMIN_TOKEN")


def dev_admin() -> bool:
    return env("HOMEWORTH_DEV_ADMIN").lower() in {"1", "true", "yes"}


def rentcast_monthly_budget() -> int:
    raw = env("HOMEWORTH_RENTCAST_MONTHLY_BUDGET", "50")
    try:
        return max(int(raw), 0)
    except ValueError:
        return 50


def instant_alert_cooldown_minutes() -> int:
    raw = env("LO_INSTANT_ALERT_COOLDOWN_MINUTES", "15")
    try:
        return max(int(raw), 0)
    except ValueError:
        return 15


def visitor_alert_cooldown_minutes() -> int:
    raw = env("VISITOR_ALERT_COOLDOWN_MINUTES", "20")
    try:
        return max(int(raw), 0)
    except ValueError:
        return 20


LEGACY_LO_CONTACT_EMAIL = "zchayo@mfmbankers.com"
PREVIOUS_LO_ALERT_EMAIL = "zalmanchayo@gmail.com"
DEFAULT_LO_ALERT_EMAIL = "zalman@wecanlendit.com"


def lo_alert_email() -> str:
    """Inbox for default loan-officer alerts and recaps.

    HOMEWORTH_LO_ALERT_EMAIL overrides the standing default. The work mailbox
    is never used as a silent fallback.
    """
    configured = env("HOMEWORTH_LO_ALERT_EMAIL")
    if configured:
        return mailbox_address(configured) or configured
    return DEFAULT_LO_ALERT_EMAIL


def lo_alerts_disabled() -> bool:
    return env("HOMEWORTH_LO_ALERTS_DISABLED").lower() in {"1", "true", "yes"}


def lo_alerts_sync() -> bool:
    return env("HOMEWORTH_LO_ALERTS_SYNC").lower() in {"1", "true", "yes"}


def resend_webhook_secret() -> str:
    return env("RESEND_WEBHOOK_SECRET")


def auto_scheduler_enabled() -> bool:
    return env("HOMEWORTH_AUTO_SCHEDULER").lower() in {"1", "true", "yes"}
