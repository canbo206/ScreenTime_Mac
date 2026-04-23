"""Helper utilities for the ScreenTime website blocker."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Iterable


HOSTS_PATH = Path("/etc/hosts")
BACKUP_DIR = Path.home() / ".screentime_backups"
START_MARKER = "# --- ScreenTime Block Start ---"
END_MARKER = "# --- ScreenTime Block End ---"
REDIRECT_IP = "127.0.0.1"


# Return current local timestamp for backup file naming.
def timestamp() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")


# Ensure backup directory exists before writing files.
def ensure_backup_dir() -> Path:
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    return BACKUP_DIR


# Create deterministic backup path for the current run.
def next_backup_path() -> Path:
    ensure_backup_dir()
    return BACKUP_DIR / f"hosts_backup_{timestamp()}.txt"


# Remove duplicate items while keeping the first-seen order.
def remove_duplicates_in_order(values: Iterable[str]) -> list[str]:
    seen = set()
    output: list[str] = []
    for value in values:
        if value not in seen:
            seen.add(value)
            output.append(value)
    return output

