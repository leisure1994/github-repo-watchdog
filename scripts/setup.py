#!/usr/bin/env python3
"""
Interactive setup wizard for GitHub Repo Watchdog.
Generates config.json from template.
"""

import json
from pathlib import Path

TEMPLATE_PATH = Path(__file__).parent.parent / "assets" / "config.template.json"
CONFIG_PATH = Path(__file__).parent.parent / "assets" / "config.json"


def main():
    print("=" * 50)
    print("  🐙 GitHub Repo Watchdog — Setup")
    print("=" * 50)
    print()

    # Load template
    with open(TEMPLATE_PATH, "r", encoding="utf-8") as f:
        config = json.load(f)

    # GitHub token
    token = input("GitHub Personal Access Token (ghp_xxx): ").strip()
    if token:
        config["github_token"] = token

    # Feishu webhook
    webhook = input("Feishu Webhook URL (https://open.feishu.cn/...): ").strip()
    if webhook:
        config["feishu_webhook"] = webhook

    # Check interval
    interval = input("Check interval in minutes [5]: ").strip()
    if interval.isdigit():
        config["check_interval_minutes"] = int(interval)

    # Repos
    print("\n--- Repos to Monitor ---")
    repos = []
    while True:
        owner = input("  GitHub owner (e.g. leisure1994) or 'done': ").strip()
        if owner.lower() in ("done", "", "q"):
            break
        repo = input("  Repo name: ").strip()
        alias = input(f"  Alias [{repo}]: ").strip() or repo
        repos.append({"owner": owner, "repo": repo, "alias": alias})
        print()

    if repos:
        config["repos"] = repos

    # Event types
    print("\n--- Event Types to Watch ---")
    print("Available: stars, forks, issues, pulls, releases, comments")
    events_input = input("Event types (comma-separated, default all): ").strip()
    if events_input:
        config["event_types"] = [e.strip() for e in events_input.split(",")]

    # Notify on first run?
    notify_first = input("\nNotify on first run? (captures baseline + sends) [n]: ").strip().lower()
    config["notify_on_first_run"] = notify_first in ("y", "yes", "true", "1")

    # Save
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)

    print(f"\n✅ Config saved to: {CONFIG_PATH}")
    print(f"   Repos: {len(config['repos'])}")
    print(f"   Interval: {config['check_interval_minutes']} min")
    print(f"\nNext: python scripts/watchdog.py")


if __name__ == "__main__":
    main()
