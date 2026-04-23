# GitHub Repo Watchdog

实时监控指定 GitHub 仓库的 Stars、Forks、Issues、PRs、Releases、Comments，通过 GitHub API 轮询检测变化，并通过飞书消息实时推送通知。

## 功能

- 实时监控仓库指标变化
- 支持多仓库同时监控
- 支持事件类型过滤（只看 stars、只看 issues 等）
- 飞书消息实时推送
- 持久化状态存储，避免重复通知
- 可配置轮询间隔（默认 5 分钟）

## 安装

```bash
# 克隆仓库
git clone https://github.com/<your-username>/github-repo-watchdog.git
cd github-repo-watchdog

# 安装依赖
pip install -r requirements.txt

# 复制配置模板
cp assets/config.template.json memory/config.json

# 编辑配置
vim memory/config.json
```

## 配置

编辑 `memory/config.json`：

```json
{
  "feishu_webhook": "https://open.feishu.cn/open-apis/bot/v2/hook/xxx",
  "repos": [
    {
      "owner": "leisure-fighting",
      "repo": "urhox",
      "event_types": ["stars", "forks", "issues", "pulls", "releases"],
      "interval": 300
    }
  ],
  "global_interval": 300,
  "github_token": "ghp_xxx"
}
```

### 配置项说明

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| feishu_webhook | string | 是 | 飞书机器人 Webhook URL |
| repos | array | 是 | 监控的仓库列表 |
| repos[].owner | string | 是 | 仓库所有者 |
| repos[].repo | string | 是 | 仓库名 |
| repos[].event_types | array | 否 | 监控事件类型，默认全部 |
| repos[].interval | number | 否 | 该仓库轮询间隔（秒），默认 300 |
| global_interval | number | 否 | 全局默认轮询间隔（秒），默认 300 |
| github_token | string | 否 | GitHub Personal Access Token，用于提高 API 限额 |

### 事件类型

- `stars` - Star 数量变化
- `forks` - Fork 数量变化
- `issues` - Issues 数量变化（含新增/关闭）
- `pulls` - Pull Requests 数量变化
- `releases` - 新版本发布
- `comments` - 新评论（Issue/PR/Commit 评论）

## 使用

### 启动监控

```bash
python scripts/watchdog.py
```

### 后台运行

```bash
# 使用 nohup
nohup python scripts/watchdog.py > watchdog.log 2>&1 &

# 使用 systemd（推荐）
sudo cp systemd/github-repo-watchdog.service /etc/systemd/system/
sudo systemctl enable github-repo-watchdog
sudo systemctl start github-repo-watchdog
```

### 查看状态

```bash
# 查看持久化状态
cat memory/state.json

# 查看日志
tail -f watchdog.log
```

## 飞书通知示例

```
🐙 [leisure-fighting/urhox] 新 Star ⭐
用户 @xxx 点了 star
当前总计：42 ⭐

---

🐙 [leisure-fighting/urhox] 新 Issue #15 🐛
标题：Bug: 渲染异常
作者：@yyy
链接：https://github.com/leisure-fighting/urhox/issues/15

---

🐙 [leisure-fighting/urhox] 新 Release v1.2.0 🚀
发布者：@zzz
链接：https://github.com/leisure-fighting/urhox/releases/tag/v1.2.0
```

## 技术架构

```
watchdog.py          → 轮询 GitHub API
  ↓ 检测到变化
notifier.py          → 构造飞书消息并推送
  ↓ 更新状态
memory/state.json    → 持久化存储
```

## API 限额

- 未认证：60 请求/小时
- 已认证：5000 请求/小时

建议配置 `github_token` 以避免限额问题。

## 开源协议

MIT License
