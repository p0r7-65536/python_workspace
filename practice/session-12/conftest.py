"""Make session 12 modules importable when pytest is run from the repo root."""

import sys
from pathlib import Path

SESSION_DIR = Path(__file__).resolve().parent
if str(SESSION_DIR) not in sys.path:
    sys.path.insert(0, str(SESSION_DIR))
