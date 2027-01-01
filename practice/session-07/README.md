# Session 7 — HTTP, JSON, and secrets

Practice after reading `http_request.py` and `send_email.py`. The original demos stay unchanged.

## What the demos miss

- `http_request.py` calls a placeholder URL, sets no timeout, and never checks the HTTP status.
- `send_email.py` stores a mailbox password in source. Treat that password as leaked. Reed must change it at the mail provider. This folder does not copy, print, or reuse that secret.

## Setup

Python 3.12. The HTTP script needs `requests`:

```bash
python3 -m pip install -r practice/session-07/requirements.txt
```

## Run

From the repo root:

```bash
python3 practice/session-07/fetch_json.py
python3 practice/session-07/mail_from_env.py
```

`fetch_json.py` starts a local HTTP server on `127.0.0.1`, fetches JSON with `timeout=10`, and needs no internet.

`mail_from_env.py` reads host, user, and password from environment variables. If any are missing, it skips sending and says so. Even when they are set, this practice script never opens an SMTP connection and never sends mail.

Optional dry-run with dummy values (not a real mailbox):

```bash
SMTP_HOST=smtp.example.com SMTP_USER=learner SMTP_PASSWORD=not-a-real-secret \
  MAIL_TO=learner@example.com python3 practice/session-07/mail_from_env.py
```

The password is loaded and then left unprinted.
