from __future__ import annotations
import subprocess
import tempfile
from pathlib import Path
from typing import List

from utils import END_MARKER, HOSTS_PATH, REDIRECT_IP, START_MARKER, next_backup_path, remove_duplicates_in_order


# Read full hosts file contents as text.
def read_hosts_text() -> str:
    return HOSTS_PATH.read_text(encoding="utf-8")


# Save a backup copy before making any modifications.
def backup_hosts_file() -> Path:
    backup_path = next_backup_path()
    backup_path.write_text(read_hosts_text(), encoding="utf-8")
    return backup_path


# Return domains currently managed by ScreenTime markers.
def get_current_blocked_domains(hosts_text: str) -> List[str]:
    lines = hosts_text.splitlines()
    if START_MARKER not in lines or END_MARKER not in lines:
        return []

    start_idx = lines.index(START_MARKER)
    end_idx = lines.index(END_MARKER)
    blocked: List[str] = []

    for line in lines[start_idx + 1 : end_idx]:
        parts = line.split()
        if len(parts) >= 2 and parts[0] == REDIRECT_IP:
            blocked.append(parts[1])

    return remove_duplicates_in_order(blocked)


# Remove any existing ScreenTime block section from hosts text.
def remove_screentime_block(hosts_text: str) -> str:
    lines = hosts_text.splitlines()
    if START_MARKER not in lines or END_MARKER not in lines:
        return hosts_text.rstrip("\n")

    start_idx = lines.index(START_MARKER)
    end_idx = lines.index(END_MARKER)
    kept = lines[:start_idx] + lines[end_idx + 1 :]
    return "\n".join(kept).rstrip("\n")


# Build hosts text that includes a fresh ScreenTime block section.
def build_hosts_with_blocked_domains(hosts_text: str, domains: List[str]) -> str:
    cleaned = remove_screentime_block(hosts_text)
    domains = remove_duplicates_in_order(domains)
    if not domains:
        return cleaned + "\n"

    block_lines = [START_MARKER]
    for domain in domains:
        block_lines.append(f"{REDIRECT_IP} {domain}")
        block_lines.append(f"{REDIRECT_IP} www.{domain}")
    block_lines.append(END_MARKER)

    return cleaned + "\n\n" + "\n".join(block_lines) + "\n"


# Write hosts text using sudo copy because /etc/hosts is protected.
def write_hosts_with_sudo(new_hosts_text: str) -> None:
    with tempfile.NamedTemporaryFile("w", delete=False, encoding="utf-8") as temp_file:
        temp_file.write(new_hosts_text)
        temp_path = temp_file.name

    subprocess.run(["sudo", "cp", temp_path, str(HOSTS_PATH)], check=True)
    subprocess.run(["rm", "-f", temp_path], check=True)


# Try to flush DNS cache so changes take effect immediately.
def flush_dns_cache() -> None:
    subprocess.run(["sudo", "dscacheutil", "-flushcache"], check=False)
    subprocess.run(["sudo", "killall", "-HUP", "mDNSResponder"], check=False)

