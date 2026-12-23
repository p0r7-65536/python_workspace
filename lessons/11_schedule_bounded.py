"""Optional after session 5 — run a scheduled job a few times, then stop.

schedule_demo.py loops forever. This lesson uses the standard library so it
runs without the third-party schedule package, and it stops after three runs.

Run:
    python3 lessons/11_schedule_bounded.py
"""

from __future__ import annotations

import time


def run_every(interval_seconds: float, times: int, job) -> int:
    """Call job() `times` times, waiting interval_seconds between calls."""
    completed = 0
    while completed < times:
        job(completed + 1)
        completed += 1
        if completed < times:
            time.sleep(interval_seconds)
    return completed


def main() -> None:
    def job(run_number: int) -> None:
        print(f"job run {run_number}")

    completed = run_every(0.2, 3, job)
    print("stopped after", completed, "runs")


if __name__ == "__main__":
    main()
