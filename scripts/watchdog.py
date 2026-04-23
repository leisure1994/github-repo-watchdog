#!/usr/bin/env python3
"""
GitHub Repo Watchdog - 核心监控引擎

功能：
- 轮询 GitHub API 获取仓库统计信息
- 对比上次状态检测变化
- 调用 notifier 推送飞书消息
- 持久化状态到 memory/state.json
"""

import json
import time
import sys
import os
from datetime import datetime

import requests

# 文件路径
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_PATH = os.path.join(BASE_DIR, "memory", "config.json")
STATE_PATH = os.path.join(BASE_DIR, "memory", "state.json")

# GitHub API 基础 URL
GITHUB_API = "https://api.github.com"

# 默认请求头
DEFAULT_HEADERS = {
    "Accept": "application/vnd.github.v3+json",
    "User-Agent": "github-repo-watchdog/1.0"
}


def load_config():
    """加载配置文件"""
    if not os.path.exists(CONFIG_PATH):
        print(f"[错误] 配置文件不存在: {CONFIG_PATH}")
        print("请先运行: python scripts/setup.py")
        sys.exit(1)
    
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def load_state():
    """加载持久化状态"""
    if not os.path.exists(STATE_PATH):
        return {}
    
    with open(STATE_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def save_state(state):
    """保存持久化状态"""
    with open(STATE_PATH, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)


def get_headers(config):
    """获取带认证的请求头"""
    headers = DEFAULT_HEADERS.copy()
    token = config.get("github_token", "")
    if token:
        headers["Authorization"] = f"token {token}"
    return headers


def fetch_repo_info(owner, repo, headers):
    """获取仓库基本信息"""
    url = f"{GITHUB_API}/repos/{owner}/{repo}"
    resp = requests.get(url, headers=headers, timeout=30)
    
    if resp.status_code == 404:
        print(f"[错误] 仓库不存在: {owner}/{repo}")
        return None
    elif resp.status_code == 403:
        print(f"[错误] API 限额已满，请配置 github_token")
        return None
    elif resp.status_code != 200:
        print(f"[错误] API 返回 {resp.status_code}: {resp.text}")
        return None
    
    return resp.json()


def fetch_issues(owner, repo, headers, state="open", per_page=10):
    """获取 Issues 列表"""
    url = f"{GITHUB_API}/repos/{owner}/{repo}/issues"
    params = {"state": state, "per_page": per_page, "sort": "created", "direction": "desc"}
    resp = requests.get(url, headers=headers, params=params, timeout=30)
    
    if resp.status_code != 200:
        return []
    
    # 过滤掉 PR（GitHub API 中 PR 也是 issue）
    items = resp.json()
    return [i for i in items if "pull_request" not in i]


def fetch_pulls(owner, repo, headers, state="open", per_page=10):
    """获取 Pull Requests 列表"""
    url = f"{GITHUB_API}/repos/{owner}/{repo}/pulls"
    params = {"state": state, "per_page": per_page, "sort": "created", "direction": "desc"}
    resp = requests.get(url, headers=headers, params=params, timeout=30)
    
    if resp.status_code != 200:
        return []
    
    return resp.json()


def fetch_releases(owner, repo, headers, per_page=5):
    """获取 Releases 列表"""
    url = f"{GITHUB_API}/repos/{owner}/{repo}/releases"
    params = {"per_page": per_page}
    resp = requests.get(url, headers=headers, params=params, timeout=30)
    
    if resp.status_code != 200:
        return []
    
    return resp.json()


def fetch_recent_comments(owner, repo, headers, per_page=10):
    """获取最近的评论"""
    url = f"{GITHUB_API}/repos/{owner}/{repo}/issues/comments"
    params = {"per_page": per_page, "sort": "created", "direction": "desc"}
    resp = requests.get(url, headers=headers, params=params, timeout=30)
    
    if resp.status_code != 200:
        return []
    
    return resp.json()


def check_repo_changes(repo_key, current, previous, event_types):
    """
    检测仓库变化，返回变化列表
    
    current: 当前数据
    previous: 上次数据
    event_types: 监控的事件类型
    """
    changes = []
    
    # Stars 变化
    if "stars" in event_types:
        curr_stars = current.get("stargazers_count", 0)
        prev_stars = previous.get("stargazers_count", 0) if previous else 0
        
        if curr_stars > prev_stars:
            changes.append({
                "type": "stars",
                "repo": current.get("full_name", repo_key),
                "diff": curr_stars - prev_stars,
                "current": curr_stars,
                "message": f"⭐ 新增 {curr_stars - prev_stars} 个 Star，总计 {curr_stars} ⭐"
            })
    
    # Forks 变化
    if "forks" in event_types:
        curr_forks = current.get("forks_count", 0)
        prev_forks = previous.get("forks_count", 0) if previous else 0
        
        if curr_forks > prev_forks:
            changes.append({
                "type": "forks",
                "repo": current.get("full_name", repo_key),
                "diff": curr_forks - prev_forks,
                "current": curr_forks,
                "message": f"🍴 新增 {curr_forks - prev_forks} 个 Fork，总计 {curr_forks} 🍴"
            })
    
    # Issues 变化
    if "issues" in event_types:
        curr_open = current.get("open_issues_count", 0)
        prev_open = previous.get("open_issues_count", 0) if previous else 0
        
        if curr_open != prev_open:
            diff = curr_open - prev_open
            if diff > 0:
                changes.append({
                    "type": "issues",
                    "repo": current.get("full_name", repo_key),
                    "diff": diff,
                    "current": curr_open,
                    "message": f"🐛 新增 {diff} 个 Issue，当前共 {curr_open} 个未解决"
                })
            else:
                changes.append({
                    "type": "issues",
                    "repo": current.get("full_name", repo_key),
                    "diff": diff,
                    "current": curr_open,
                    "message": f"✅ 关闭 {abs(diff)} 个 Issue，当前共 {curr_open} 个未解决"
                })
    
    return changes


def check_new_items(repo_key, current_items, previous_ids, event_type, repo_full_name):
    """
    检测新增条目（Issues / PRs / Releases / Comments）
    
    current_items: 当前获取的列表
    previous_ids: 上次记录的 ID 集合
    event_type: 事件类型
    repo_full_name: 仓库全名
    """
    changes = []
    
    if not previous_ids:
        # 首次运行，只记录不通知
        return changes
    
    for item in current_items:
        item_id = item.get("id")
        if item_id not in previous_ids:
            # 新增条目
            if event_type == "issues":
                changes.append({
                    "type": "new_issue",
                    "repo": repo_full_name,
                    "number": item.get("number"),
                    "title": item.get("title", "无标题"),
                    "author": item.get("user", {}).get("login", "未知"),
                    "url": item.get("html_url", ""),
                    "message": f"🐛 新 Issue #{item.get('number')}\n标题：{item.get('title', '无标题')}\n作者：@{item.get('user', {}).get('login', '未知')}"
                })
            elif event_type == "pulls":
                changes.append({
                    "type": "new_pull",
                    "repo": repo_full_name,
                    "number": item.get("number"),
                    "title": item.get("title", "无标题"),
                    "author": item.get("user", {}).get("login", "未知"),
                    "url": item.get("html_url", ""),
                    "message": f"🔀 新 PR #{item.get('number')}\n标题：{item.get('title', '无标题')}\n作者：@{item.get('user', {}).get('login', '未知')}"
                })
            elif event_type == "releases":
                changes.append({
                    "type": "new_release",
                    "repo": repo_full_name,
                    "tag": item.get("tag_name", "未知"),
                    "name": item.get("name", "无名称"),
                    "author": item.get("author", {}).get("login", "未知"),
                    "url": item.get("html_url", ""),
                    "message": f"🚀 新 Release {item.get('tag_name', '未知')}\n名称：{item.get('name', '无名称')}\n发布者：@{item.get('author', {}).get('login', '未知')}"
                })
            elif event_type == "comments":
                changes.append({
                    "type": "new_comment",
                    "repo": repo_full_name,
                    "author": item.get("user", {}).get("login", "未知"),
                    "url": item.get("html_url", ""),
                    "message": f"💬 新评论\n作者：@{item.get('user', {}).get('login', '未知')}\n内容：{item.get('body', '')[:100]}..."
                })
    
    return changes


def fetch_repo_data(owner, repo, headers, event_types):
    """
    获取仓库完整数据
    
    返回: {
        "info": 仓库基本信息,
        "issues": issues 列表,
        "pulls": PR 列表,
        "releases": releases 列表,
        "comments": 评论列表
    }
    """
    data = {}
    
    # 基本信息（必需）
    data["info"] = fetch_repo_info(owner, repo, headers)
    if not data["info"]:
        return None
    
    # Issues
    if "issues" in event_types:
        data["issues"] = fetch_issues(owner, repo, headers)
    
    # Pull Requests
    if "pulls" in event_types:
        data["pulls"] = fetch_pulls(owner, repo, headers)
    
    # Releases
    if "releases" in event_types:
        data["releases"] = fetch_releases(owner, repo, headers)
    
    # Comments
    if "comments" in event_types:
        data["comments"] = fetch_recent_comments(owner, repo, headers)
    
    return data


def process_repo(repo_config, headers, state):
    """
    处理单个仓库的监控逻辑
    
    repo_config: 仓库配置
    headers: 请求头
    state: 当前状态
    
    返回: (新状态, 变化列表)
    """
    owner = repo_config["owner"]
    repo = repo_config["repo"]
    repo_key = f"{owner}/{repo}"
    event_types = repo_config.get("event_types", ["stars", "forks", "issues", "pulls", "releases"])
    
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 检查 {repo_key} ...")
    
    # 获取当前数据
    current_data = fetch_repo_data(owner, repo, headers, event_types)
    if not current_data:
        return state, []
    
    # 获取上次状态
    previous_state = state.get(repo_key, {})
    
    # 检测变化
    all_changes = []
    
    # 1. 基本指标变化（stars, forks, issues 数量）
    if current_data.get("info"):
        changes = check_repo_changes(
            repo_key,
            current_data["info"],
            previous_state.get("info"),
            event_types
        )
        all_changes.extend(changes)
    
    # 2. 新增 Issues
    if "issues" in event_types and current_data.get("issues"):
        previous_issue_ids = set(previous_state.get("issue_ids", []))
        current_issue_ids = {i.get("id") for i in current_data["issues"]}
        changes = check_new_items(
            repo_key,
            current_data["issues"],
            previous_issue_ids,
            "issues",
            current_data["info"].get("full_name", repo_key)
        )
        all_changes.extend(changes)
        state[repo_key]["issue_ids"] = list(current_issue_ids)
    
    # 3. 新增 PRs
    if "pulls" in event_types and current_data.get("pulls"):
        previous_pull_ids = set(previous_state.get("pull_ids", []))
        current_pull_ids = {i.get("id") for i in current_data["pulls"]}
        changes = check_new_items(
            repo_key,
            current_data["pulls"],
            previous_pull_ids,
            "pulls",
            current_data["info"].get("full_name", repo_key)
        )
        all_changes.extend(changes)
        state[repo_key]["pull_ids"] = list(current_pull_ids)
    
    # 4. 新增 Releases
    if "releases" in event_types and current_data.get("releases"):
        previous_release_ids = set(previous_state.get("release_ids", []))
        current_release_ids = {i.get("id") for i in current_data["releases"]}
        changes = check_new_items(
            repo_key,
            current_data["releases"],
            previous_release_ids,
            "releases",
            current_data["info"].get("full_name", repo_key)
        )
        all_changes.extend(changes)
        state[repo_key]["release_ids"] = list(current_release_ids)
    
    # 5. 新增 Comments
    if "comments" in event_types and current_data.get("comments"):
        previous_comment_ids = set(previous_state.get("comment_ids", []))
        current_comment_ids = {i.get("id") for i in current_data["comments"]}
        changes = check_new_items(
            repo_key,
            current_data["comments"],
            previous_comment_ids,
            "comments",
            current_data["info"].get("full_name", repo_key)
        )
        all_changes.extend(changes)
        state[repo_key]["comment_ids"] = list(current_comment_ids)
    
    # 更新状态
    state[repo_key]["info"] = {
        "stargazers_count": current_data["info"].get("stargazers_count", 0),
        "forks_count": current_data["info"].get("forks_count", 0),
        "open_issues_count": current_data["info"].get("open_issues_count", 0),
        "full_name": current_data["info"].get("full_name", repo_key),
        "updated_at": datetime.now().isoformat()
    }
    
    return state, all_changes


def main():
    """主循环"""
    print("=" * 50)
    print("GitHub Repo Watchdog 启动")
    print("=" * 50)
    
    # 加载配置
    config = load_config()
    
    # 检查飞书 Webhook
    webhook = config.get("feishu_webhook", "")
    if not webhook or "YOUR_WEBHOOK_TOKEN" in webhook:
        print("[错误] 飞书 Webhook 未配置")
        print("请先编辑 memory/config.json 配置 webhook")
        sys.exit(1)
    
    # 导入 notifier
    sys.path.insert(0, os.path.join(BASE_DIR, "scripts"))
    import notifier
    
    # 获取请求头
    headers = get_headers(config)
    
    # 加载状态
    state = load_state()
    
    # 获取全局轮询间隔
    global_interval = config.get("global_interval", 300)
    
    # 获取仓库列表
    repos = config.get("repos", [])
    if not repos:
        print("[错误] 没有配置要监控的仓库")
        sys.exit(1)
    
    print(f"监控 {len(repos)} 个仓库，全局间隔 {global_interval} 秒")
    print("-" * 50)
    
    # 主循环
    while True:
        try:
            for repo_config in repos:
                owner = repo_config["owner"]
                repo = repo_config["repo"]
                repo_key = f"{owner}/{repo}"
                
                # 确保仓库在状态中有记录
                if repo_key not in state:
                    state[repo_key] = {}
                
                # 处理仓库
                state, changes = process_repo(repo_config, headers, state)
                
                # 推送通知
                if changes:
                    print(f"  检测到 {len(changes)} 个变化")
                    for change in changes:
                        print(f"  - {change['message']}")
                        notifier.send_feishu_notification(webhook, change)
                else:
                    print(f"  无变化")
                
                # 保存状态
                save_state(state)
                
                # 仓库级别间隔
                repo_interval = repo_config.get("interval", global_interval)
                time.sleep(1)  # 仓库间短暂间隔
            
            # 全局间隔
            print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 等待 {global_interval} 秒...")
            time.sleep(global_interval)
            
        except KeyboardInterrupt:
            print("\n[信息] 收到中断信号，正在退出...")
            save_state(state)
            break
        except Exception as e:
            print(f"[错误] 主循环异常: {e}")
            time.sleep(60)  # 异常后等待 1 分钟


if __name__ == "__main__":
    main()
