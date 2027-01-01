"""Allow `python -m app` from the music_player folder."""

from app.main_window import run


if __name__ == "__main__":
    raise SystemExit(run())
