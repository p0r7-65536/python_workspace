"""Session 7 — load mail settings from the environment. Never hardcode a password.

send_email.py stores a mailbox password in source. Do not copy that file.
This script reads host, user, and password from the environment. If any are
missing, it skips sending and says so. It never sends real email.

Run:
    python3 practice/session-07/mail_from_env.py
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from email.message import EmailMessage

REQUIRED = ("SMTP_HOST", "SMTP_USER", "SMTP_PASSWORD", "MAIL_TO")


@dataclass(frozen=True)
class MailSettings:
    host: str
    user: str
    password: str
    mail_to: str
    port: int = 587
    mail_from: str = ""


def missing_mail_vars() -> list[str]:
    """Return the names of required variables that are unset or blank."""
    missing: list[str] = []
    for name in REQUIRED:
        value = os.environ.get(name, "")
        if name == "SMTP_PASSWORD":
            if not value:
                missing.append(name)
        elif not value.strip():
            missing.append(name)
    return missing


def load_mail_settings() -> MailSettings | None:
    """Return settings when every required variable is set, otherwise None."""
    if missing_mail_vars():
        return None
    port_text = os.environ.get("SMTP_PORT", "587").strip() or "587"
    user = os.environ["SMTP_USER"].strip()
    mail_from = os.environ.get("MAIL_FROM", "").strip() or user
    return MailSettings(
        host=os.environ["SMTP_HOST"].strip(),
        user=user,
        password=os.environ["SMTP_PASSWORD"],
        mail_to=os.environ["MAIL_TO"].strip(),
        port=int(port_text),
        mail_from=mail_from,
    )


def build_message(settings: MailSettings) -> EmailMessage:
    """Build a plain-text message. This does not send it."""
    message = EmailMessage()
    message["From"] = settings.mail_from
    message["To"] = settings.mail_to
    message["Subject"] = "Session 7 practice"
    message.set_content("Practice message. This script does not send mail.")
    return message


def main() -> None:
    missing = missing_mail_vars()
    if missing:
        print("Missing mail settings:", ", ".join(missing))
        print("Skipping send. Set the variables in the environment; do not put them in source.")
        return

    settings = load_mail_settings()
    if settings is None:
        print("Skipping send. Mail settings are incomplete.")
        return

    message = build_message(settings)
    # Print host, user, and recipient only. Never print the password.
    print(f"loaded settings for {settings.host}:{settings.port} as {settings.user}")
    print(f"would send to {settings.mail_to} with subject {message['Subject']!r}")
    print("password loaded from the environment; value is not shown")
    print("skipping send: this practice script never sends real email")


if __name__ == "__main__":
    main()
