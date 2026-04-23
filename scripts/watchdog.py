#!/usr/bin/env python3
"""
GitHub Repo Watchdog — Core Monitoring Engine
Polls GitHub API, detects changes, triggers notifications.
"""

import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

from notifier import FeishuNotifier

CONFIG_PATH = Path(__file__).parent.parent / "assets" / "config.json"
STATE_PATH = Path(__file__).parent.parent / "memory" / "state.json"


def load_config():
    if not CONFIG_PATH.exists():
        print(f"[ERROR] Config not found: {CONFIG_PATH}")
        print("Run: python scripts/setup.py")
        sys.exit(1)
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def load_state():
    if not STATE_PATH.exists():
        return {}
    with open(STATE_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def save_state(state):
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(STATE_PATH, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2, ensure_ascii=False)


def fetch_repo_data(owner, repo, token):
    """Fetch core repo stats from GitHub API."""
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json",
        "User-Agent": "github-repo-watchdog/1.0"
    }
    url = f"https://api.github.com/repos/{owner}/{repo}"
    r = requests.get(url, headers=headers, timeout=30)
    if r.status_code != 200:
        print(f"[WARN] Failed to fetch {owner}/{repo}: {r.status_code} {r.text[:200]}")
        return None
    return r.json()


def fetch_stargazers(owner, repo, token, since=None):
    """Fetch recent stargazers."""
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json",
        "User-Agent": "github-repo-watchdog/1.0"
    }
    url = f"https://api.github.com/repos/{owner}/{repo}/stargazers"
    params = {"per_page": 30}
    if since:
        params["since"] = since
    r = requests.get(url, headers=headers, params=params, timeout=30)
    if r.status_code != 200:
        return []
    return r.json()


def fetch_issues(owner, repo, token, state="all", since=None):
    """Fetch recent issues/PRs."""
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json",
        "User-Agent": "github-repo-watchdog/1.0"
    }
    url = f"https://api.github.com/repos/{owner}/{repo}/issues"
    params = {"state": state, "sort": "updated", "direction": "desc", "per_page": 30}
    if since:
        params["since"] = since
    r = requests.get(url, headers=headers, params=params, timeout=30)
    if r.status_code != 200:
        return []
    # Filter out PRs if we want pure issues
    return r.json()


def fetch_releases(owner, repo, token):
    """Fetch latest releases."""
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json",
        "User-Agent": "github-repo-watchdog/1.0"
    }
    url = f"https://api.github.com/repos/{owner}/{repo}/releases"
    params = {"per_page": 10}
    r = requests.get(url, headers=headers, params=params, timeout=30)
    if r.status_code != 200:
        return []
    return r.json()


def fetch_comments(owner, repo, token, since=None):
    """Fetch recent issue/PR comments."""
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json",
        "User-Agent": "github-repo-watchdog/1.0"
    }
    url = f"https://api.github.com/repos/{owner}/{repo}/issues/comments"
    params = {"sort": "updated", "direction": "desc", "per_page": 30}
    if since:
        params["since"] = since
    r = requests.get(url, headers=headers, params=params, timeout=30)
    if r.status_code != 200:
        return []
    return r.json()


def check_repo(repo_config, config, state, notifier, is_first_run=False):
    """Check a single repo for changes."""
    owner = repo_config["owner"]
    repo = repo_config["repo"]
    alias = repo_config.get("alias", repo)
    repo_key = f"{owner}/{repo}"
    token = config["github_token"]
    event_types = config.get("event_types", ["stars", "forks", "issues", "pulls", "releases", "comments"])
    last_state = state.get(repo_key, {})
    changes = []

    # Fetch core stats
    data = fetch_repo_data(owner, repo, token)
    if not data:
        return

    current = {
        "stars": data.get("stargazers_count", 0),
        "forks": data.get("forks_count", 0),
        "open_issues": data.get("open_issues_count", 0),
        "watchers": data.get("watchers_count", 0),
        "last_check": datetime.now(timezone.utc).isoformat()
    }

    if is_first_run and not config.get("notify_on_first_run", False):
        # Just save baseline, no notifications
        state[repo_key] = {**current, "latest_release": last_state.get("latest_release")}
        save_state(state)
        print(f"[BASELINE] {repo_key}: ⭐{current['stars']} 🍴{current['forks']} 🐛{current['open_issues']}")
        return

    # --- Stars ---
    if "stars" in event_types:
        old_stars = last_state.get("stars", 0)
        if current["stars"] > old_stars:
            new_count = current["stars"] - old_stars
            # Try to get who starred
            stargazers = fetch_stargazers(owner, repo, token)
            users = []
            for sg in stargazers[:new_count]:
                users.append(sg.get("login", "unknown"))
            user_str = ", ".join([f"@{u}" for u in users]) if users else "someone"
            changes.append({
                "type": "stars",
                "repo": alias,
                "repo_key": repo_key,
                "message": f"🐙 **[{alias}]** New Star{'s' if new_count > 1 else ''} ⭐\n{user_str} just starred your repo\n**Total: {current['stars']} ⭐**",
                "delta": new_count
            })

    # --- Forks ---
    if "forks" in event_types:
        old_forks = last_state.get("forks", 0)
        if current["forks"] > old_forks:
            new_count = current["forks"] - old_forks
            changes.append({
                "type": "forks",
                "repo": alias,
                "repo_key": repo_key,
                "message": f"🐙 **[{alias}]** New Fork{'s' if new_count > 1 else ''} 🍴\n**Total: {current['forks']} 🍴**",
                "delta": new_count
            })

    # --- Issues ---
    if "issues" in event_types:
        old_open = last_state.get("open_issues", 0)
        if current["open_issues"] != old_open:
            # Fetch recent issues for details
            issues = fetch_issues(owner, repo, token, state="all")
            new_issues = [i for i in issues if i.get("pull_request") is None][:5]
            for issue in new_issues:
                issue_num = issue.get("number", "?")
                title = issue.get("title", "No title")
                author = issue.get("user", {}).get("login", "unknown")
                state_str = issue.get("state", "open")
                emoji = "🐛" if state_str == "open" else "✅"
                changes.append({
                    "type": "issues",
                    "repo": alias,
                    "repo_key": repo_key,
                    "message": f"🐙 **[{alias}]** Issue #{issue_num} {emoji}\n\"{title}\"\nby @{author} | {state_str}",
                    "delta": 1
                })

    # --- Releases ---
    if "releases" in event_types:
        releases = fetch_releases(owner, repo, token)
        if releases:
            latest = releases[0]
            latest_tag = latest.get("tag_name", "")
            old_release = last_state.get("latest_release")
            if latest_tag and latest_tag != old_release:
                changes.append({
                    "type": "releases",
                    "repo": alias,
                    "repo_key": repo_key,
                    "message": f"🐙 **[{alias}]** New Release 🚀\n**{latest_tag}**\n{latest.get('name', '')}\n{latest.get('html_url', '')}",
                    "delta": 1
                })
                current["latest_release"] = latest_tag

    # Save state
    state[repo_key] = {**current, "latest_release": current.get("latest_release", last_state.get("latest_release"))}
    save_state(state)

    # Send notifications
    for change in changes:
        notifier.send(change["message"])
        print(f"[NOTIFY] {change['type']} on {repo_key}")

    return len(changes)


def main():
    print("=" * 50)
    print("  🐙 GitHub Repo Watchdog — Starting")
    print("=" * 50)

    config = load_config()
    state = load_state()
    notifier = FeishuNotifier(config.get("feishu_webhook", ""))
    repos = config.get("repos", [])
    interval = config.get("check_interval_minutes", 5) * 60

    if not repos:
        print("[ERROR] No repos configured. Run setup.py")
        sys.exit(1)

    is_first_run = not state

    print(f"\n[CONFIG] Monitoring {len(repos)} repo(s)")
    for r in repos:
        print(f"  → {r['owner']}/{r['repo']} (alias: {r.get('alias', r['repo'])})")
    print(f"[CONFIG] Events: {', '.join(config.get('event_types', []))}")
    print(f"[CONFIG] Interval: {interval // 60} min\n")

    # Initial pass (baseline or notify)
    for repo_config in repos:
        try:
            check_repo(repo_config, config, state, notifier, is_first_run)
        except Exception as e:
            print(f"[ERROR] {repo_config['owner']}/{repo_config['repo']}: {e}")

    if is_first_run and not config.get("notify_on_first_run", False):
        print("\n[BASELINE] Initial state captured. Future changes will be notified.\n")

    # Main loop
    cycle = 1
    while True:
        time.sleep(interval)
        print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Cycle #{cycle}")
        for repo_config in repos:
            try:
                count = check_repo(repo_config, config, state, notifier, is_first_run=False)
                if count:
                    print(f"  ✓ {repo_config['owner']}/{repo_config['repo']}: {count} change(s)")
                else:
                    print(f"  ✓ {repo_config['owner']}/{repo_config['repo']}: no changes")
            except Exception as e:
                print(f"  ✗ {repo_config['owner']}/{repo_config['repo']}: {e}")
        cycle += 1


if __name__ == "__main__":
    main()
