#!/usr/bin/env python3
"""
GitHub Repo Watchdog - 飞书通知推送模块

功能：
- 构造飞书消息卡片
- 调用飞书 Webhook 推送通知
"""

import json
import requests


def send_feishu_notification(webhook_url, change):
    """
    发送飞书通知
    
    webhook_url: 飞书机器人 Webhook URL
    change: 变化信息字典
    """
    repo = change.get("repo", "未知仓库")
    msg_type = change.get("type", "unknown")
    message = change.get("message", "")
    url = change.get("url", "")
    
    # 构造标题
    emoji_map = {
        "stars": "⭐",
        "forks": "🍴",
        "issues": "🐛",
        "new_issue": "🐛",
        "pulls": "🔀",
        "new_pull": "🔀",
        "releases": "🚀",
        "new_release": "🚀",
        "comments": "💬",
        "new_comment": "💬"
    }
    emoji = emoji_map.get(msg_type, "📢")
    
    # 构造内容
    content = f"**🐙 [{repo}]**\n\n{emoji} {message}"
    
    if url:
        content += f"\n\n[查看详情]({url})"
    
    # 飞书卡片消息
    card = {
        "msg_type": "interactive",
        "card": {
            "config": {
                "wide_screen_mode": True
            },
            "header": {
                "title": {
                    "tag": "plain_text",
                    "content": f"🐙 GitHub 仓库更新"
                },
                "template": "blue"
            },
            "elements": [
                {
                    "tag": "div",
                    "text": {
                        "tag": "lark_md",
                        "content": content
                    }
                }
            ]
        }
    }
    
    # 发送请求
    try:
        resp = requests.post(
            webhook_url,
            json=card,
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        
        if resp.status_code == 200:
            result = resp.json()
            if result.get("code") == 0:
                print(f"  [通知] 飞书推送成功")
                return True
            else:
                print(f"  [错误] 飞书返回错误: {result}")
                return False
        else:
            print(f"  [错误] 飞书 HTTP {resp.status_code}: {resp.text}")
            return False
            
    except Exception as e:
        print(f"  [错误] 推送异常: {e}")
        return False


def send_text_notification(webhook_url, text):
    """
    发送纯文本通知（备用）
    
    webhook_url: 飞书机器人 Webhook URL
    text: 文本内容
    """
    payload = {
        "msg_type": "text",
        "content": {
            "text": text
        }
    }
    
    try:
        resp = requests.post(
            webhook_url,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        return resp.status_code == 200
    except Exception as e:
        print(f"[错误] 文本推送异常: {e}")
        return False


def test_webhook(webhook_url):
    """测试 Webhook 是否可用"""
    test_msg = {
        "msg_type": "text",
        "content": {
            "text": "🐙 GitHub Repo Watchdog 测试消息\nWebhook 配置正确！"
        }
    }
    
    try:
        resp = requests.post(
            webhook_url,
            json=test_msg,
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        
        if resp.status_code == 200:
            result = resp.json()
            return result.get("code") == 0
        return False
    except Exception:
        return False
