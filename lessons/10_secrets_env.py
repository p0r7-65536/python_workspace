"""Session 7 — read mail settings from the environment. Never hardcode a password.

send_email.py stores a real mailbox password in source. Do not copy that file.
This lesson only shows how to load settings. It does not send mail.

Run:
    python3 lessons/10_secrets_env.py
    SMTP_HOST=smtp.example.com SMTP_USER=learner SMTP_PASSWORD=not-a-real-secret \\
        python3 lessons/10_secrets_env.py
"""

from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class MailSettings:
    host: str
    user: str
    password: str
    port: int = 587


def load_mail_settings() -> MailSettings | None:
    """Return settings when every required variable is set, otherwise None."""
    host = os.environ.get("SMTP_HOST", "").strip()
    user = os.environ.get("SMTP_USER", "").strip()
    password = os.environ.get("SMTP_PASSWORD", "")
    if not host or not user or not password:
        return None
    port_text = os.environ.get("SMTP_PORT", "587")
    return MailSettings(host=host, user=user, password=password, port=int(port_text))


def main() -> None:
    settings = load_mail_settings()
    if settings is None:
        print("SMTP_HOST, SMTP_USER, and SMTP_PASSWORD are not all set.")
        print("Skipping send. That is the safe default for a lesson.")
        return

    # Print the host and user only. Never print the password.
    print(f"would connect to {settings.host}:{settings.port} as {settings.user}")
    print("password loaded from the environment; value is not shown")
    print("this lesson still does not send mail")


if __name__ == "__main__":
    main()
