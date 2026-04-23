# Skill: github-repo-watchdog

## Description

GitHub 仓库实时监控 Skill。通过 GitHub API 轮询监控指定仓库的 Stars、Forks、Issues、PRs、Releases、Comments，检测到变化时通过飞书消息实时推送通知。

## Trigger

当用户需要：
- 监控 GitHub 仓库动态
- 实时接收仓库 Stars/Issues/PRs/Releases 变化通知
- 多仓库统一管理监控
- 飞书接收 GitHub 仓库更新

## Setup

1. 复制配置模板：`cp assets/config.template.json memory/config.json`
2. 编辑 `memory/config.json`，填入：
   - 飞书机器人 Webhook URL
   - 要监控的仓库列表
   - 可选的 GitHub Personal Access Token
3. 运行：`python scripts/watchdog.py`

## Files

| 文件 | 说明 |
|------|------|
| `scripts/watchdog.py` | 核心监控引擎，轮询 GitHub API |
| `scripts/notifier.py` | 飞书通知推送模块 |
| `scripts/setup.py` | 初始化配置向导 |
| `memory/config.json` | 用户配置文件（从模板复制） |
| `memory/state.json` | 持久化状态存储 |

## Configuration

详见 README.md 中的配置说明。

## Runtime

- Python 3.8+
- 依赖：`requests`
- 无外部服务依赖（除 GitHub API 和飞书 Webhook）
