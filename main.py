from __future__ import annotations
from blocker import (
    backup_hosts_file,
    build_hosts_with_blocked_domains,
    flush_dns_cache,
    get_current_blocked_domains,
    read_hosts_text,
    write_hosts_with_sudo,
)
from parser import is_valid_domain, normalize_domain
from utils import remove_duplicates_in_order


# Read comma-separated domains from user and validate each.
def prompt_for_domains() -> list[str]:
    raw = input("Enter websites to block (comma-separated): ").strip()
    domains: list[str] = []

    for value in raw.split(","):
        domain = normalize_domain(value)
        if domain and is_valid_domain(domain):
            domains.append(domain)
        elif value.strip():
            print(f"Skipping invalid input: {value.strip()}")

    return remove_duplicates_in_order(domains)


# Print current blocked list from ScreenTime section in /etc/hosts.
def show_blocked_domains() -> list[str]:
    hosts_text = read_hosts_text()
    blocked = get_current_blocked_domains(hosts_text)
    if not blocked:
        print("No websites are currently blocked by ScreenTime.")
        return []

    print("\nCurrently blocked websites:")
    for item in blocked:
        print(f"- {item}")
    return blocked


# Add new domains to the blocked list and apply hosts update.
def block_websites() -> None:
    new_domains = prompt_for_domains()
    if not new_domains:
        print("No valid websites entered. Nothing changed.")
        return

    hosts_text = read_hosts_text()
    current_domains = get_current_blocked_domains(hosts_text)
    updated_domains = remove_duplicates_in_order(current_domains + new_domains)
    updated_hosts = build_hosts_with_blocked_domains(hosts_text, updated_domains)

    backup_path = backup_hosts_file()
    write_hosts_with_sudo(updated_hosts)
    flush_dns_cache()

    print("\nWebsites blocked successfully.")
    print(f"Backup saved to: {backup_path}")


# Remove all ScreenTime-managed blocking entries from /etc/hosts.
def unblock_all_websites() -> None:
    hosts_text = read_hosts_text()
    current_domains = get_current_blocked_domains(hosts_text)
    if not current_domains:
        print("No ScreenTime blocks found. Nothing changed.")
        return

    updated_hosts = build_hosts_with_blocked_domains(hosts_text, [])
    backup_path = backup_hosts_file()
    write_hosts_with_sudo(updated_hosts)
    flush_dns_cache()

    print("\nAll ScreenTime website blocks were removed.")
    print(f"Backup saved to: {backup_path}")


# Show CLI actions and run chosen operation.
def main() -> None:
    print("ScreenTime Website Blocker (macOS)")
    print("1) Show blocked websites")
    print("2) Block websites")
    print("3) Unblock all websites")
    print("4) Exit")

    choice = input("\nChoose an option (1-4): ").strip()
    if choice == "1":
        show_blocked_domains()
    elif choice == "2":
        block_websites()
    elif choice == "3":
        unblock_all_websites()
    elif choice == "4":
        print("Goodbye.")
    else:
        print("Invalid. Please run again and select 1-4.")


if __name__ == "__main__":
    main()

