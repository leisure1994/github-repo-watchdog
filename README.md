# 🐙 GitHub Repo Watchdog

> Real-time GitHub repository monitoring with instant Feishu notifications.

One person, one company, monitoring all your repos from one terminal.

## What It Watches

| Event | Details |
|-------|---------|
| ⭐ Stars | Who starred, running total |
| 🍴 Forks | New fork count |
| 🐛 Issues | New/closed with titles & authors |
| 🔀 PRs | New/merged/closed |
| 🚀 Releases | Version tag + release notes |
| 💬 Comments | New issue/PR comments |

## Quick Start

```bash
# 1. Clone
git clone https://github.com/leisure1994/github-repo-watchdog.git
cd github-repo-watchdog

# 2. Install
pip install requests

# 3. Configure
python scripts/setup.py

# 4. Run
python scripts/watchdog.py
```

## Feishu Notification Example

> 🐙 **[leisure-fighting]** New Star ⭐  
> @someuser just starred your repo  
> **Total: 43 ⭐**

> 🐙 **[leisure-fighting]** New Issue #3 🐛  
> "Fix memory leak in watchdog.py"  
> by @reporter | open

> 🐙 **[dining-assistant-skill]** New Release 🚀  
> **v1.1.0**  
> Added queue reservation feature  
> https://github.com/.../releases/tag/v1.1.0

## Architecture

```
watchdog.py  →  GitHub API  →  state.json  →  notifier.py  →  Feishu
    ↑______________________________________________↓
              (next cycle, 5 min default)
```

## Configuration

`assets/config.json`:

```json
{
  "github_token": "ghp_xxx",
  "feishu_webhook": "https://open.feishu.cn/open-apis/bot/v2/hook/xxx",
  "check_interval_minutes": 5,
  "repos": [
    {"owner": "leisure1994", "repo": "leisure-fighting", "alias": "主仓库"}
  ],
  "event_types": ["stars", "forks", "issues", "pulls", "releases", "comments"],
  "notify_on_first_run": false
}
```

## State Persistence

`memory/state.json` stores last-seen counts:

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

## License

MIT
