---
name: github-repo-watchdog
description: Real-time GitHub repository monitoring Skill for OpenClaw. Watches stars, forks, issues, PRs, releases, and comments across multiple repos. Detects changes via GitHub API polling and pushes instant Feishu notifications. Use when tracking repository growth, community engagement, or release activity.
---

# GitHub Repo Watchdog

Real-time GitHub repository monitoring with instant Feishu notifications.

## What It Does

- **Stars** — Who starred your repo, running total
- **Forks** — New forks count
- **Issues** — New/closed issues with titles
- **Pull Requests** — New/merged/closed PRs
- **Releases** — New releases with version + notes
- **Comments** — New issue/PR comments

## Quick Start

```bash
# 1. Install dependencies
pip install requests

# 2. Configure
python scripts/setup.py

# 3. Start watching
python scripts/watchdog.py
```

## Configuration

`assets/config.json`:

```json
{
  "github_token": "ghp_xxx",
  "feishu_webhook": "https://open.feishu.cn/open-apis/bot/v2/hook/xxx",
  "check_interval_minutes": 5,
  "repos": [
    {"owner": "leisure1994", "repo": "leisure-fighting"},
    {"owner": "leisure1994", "repo": "dining-assistant-skill"}
  ],
  "event_types": ["stars", "forks", "issues", "pulls", "releases", "comments"]
}
```

## Scripts

- `watchdog.py` — Core polling engine, state diff, notification trigger
- `notifier.py` — Feishu webhook pusher with formatted messages
- `setup.py` — Interactive config generator

## State Persistence

`memory/state.json` stores last-seen counts per repo:

```json
{
  "leisure1994/leisure-fighting": {
    "stars": 42,
    "forks": 5,
    "open_issues": 1,
    "latest_release": "v1.2.0",
    "last_check": "2026-04-23T12:00:00+08:00"
  }
}
```

## Feishu Notification Format

> 🐙 **[leisure-fighting]** New Star ⭐  
> @someuser just starred your repo  
> **Total: 43 ⭐**

> 🐙 **[leisure-fighting]** New Issue #3 🐛  
> "Fix memory leak in watchdog.py"  
> by @reporter | opened 2 min ago
