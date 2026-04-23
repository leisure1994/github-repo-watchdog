#!/usr/bin/env python3
"""
GitHub Repo Watchdog - 初始化配置向导

功能：
- 引导用户配置飞书 Webhook
- 添加监控仓库
- 测试 Webhook 连通性
"""

import json
import os
import sys

# 文件路径
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_PATH = os.path.join(BASE_DIR, "memory", "config.json")
TEMPLATE_PATH = os.path.join(BASE_DIR, "assets", "config.template.json")


def load_template():
    """加载配置模板"""
    with open(TEMPLATE_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def save_config(config):
    """保存配置"""
    os.makedirs(os.path.dirname(CONFIG_PATH), exist_ok=True)
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)
    print(f"[成功] 配置已保存到 {CONFIG_PATH}")


def setup():
    """交互式配置向导"""
    print("=" * 50)
    print("GitHub Repo Watchdog 配置向导")
    print("=" * 50)
    
    # 加载模板
    config = load_template()
    
    # 配置飞书 Webhook
    print("\n1. 飞书机器人配置")
    print("   请在飞书群中添加自定义机器人，获取 Webhook URL")
    webhook = input("   输入飞书 Webhook URL: ").strip()
    
    if not webhook:
        print("[错误] Webhook 不能为空")
        sys.exit(1)
    
    config["feishu_webhook"] = webhook
    
    # 配置 GitHub Token（可选）
    print("\n2. GitHub Token（可选，用于提高 API 限额）")
    print("   访问 https://github.com/settings/tokens 生成")
    token = input("   输入 GitHub Token（留空跳过）: ").strip()
    
    if token:
        config["github_token"] = token
    
    # 配置监控仓库
    print("\n3. 添加监控仓库")
    repos = []
    
    while True:
        print(f"\n   仓库 #{len(repos) + 1}")
        owner = input("   仓库所有者（如 leisure-fighting）: ").strip()
        
        if not owner:
            if not repos:
                print("[错误] 至少需要一个仓库")
                continue
            break
        
        repo = input("   仓库名（如 urhox）: ").strip()
        
        if not repo:
            print("[错误] 仓库名不能为空")
            continue
        
        # 事件类型
        print("   监控事件类型（默认全部）:")
        print("   1) stars  2) forks  3) issues  4) pulls  5) releases  6) comments")
        event_input = input("   输入要监控的事件编号（如 1,3,5，留空全部）: ").strip()
        
        all_events = ["stars", "forks", "issues", "pulls", "releases", "comments"]
        
        if event_input:
            try:
                indices = [int(i.strip()) - 1 for i in event_input.split(",")]
                event_types = [all_events[i] for i in indices if 0 <= i < len(all_events)]
            except (ValueError, IndexError):
                print("[警告] 输入无效，使用默认值")
                event_types = ["stars", "forks", "issues", "pulls", "releases"]
        else:
            event_types = ["stars", "forks", "issues", "pulls", "releases"]
        
        # 轮询间隔
        interval = input("   轮询间隔（秒，默认 300）: ").strip()
        interval = int(interval) if interval.isdigit() else 300
        
        repos.append({
            "owner": owner,
            "repo": repo,
            "event_types": event_types,
            "interval": interval
        })
        
        more = input("   添加更多仓库？(y/n): ").strip().lower()
        if more != "y":
            break
    
    config["repos"] = repos
    
    # 全局间隔
    print("\n4. 全局默认轮询间隔")
    global_interval = input("   秒（默认 300）: ").strip()
    config["global_interval"] = int(global_interval) if global_interval.isdigit() else 300
    
    # 保存配置
    print("\n" + "=" * 50)
    save_config(config)
    
    # 测试 Webhook
    print("\n5. 测试飞书 Webhook")
    test = input("   发送测试消息？(y/n): ").strip().lower()
    
    if test == "y":
        sys.path.insert(0, os.path.join(BASE_DIR, "scripts"))
        import notifier
        
        if notifier.test_webhook(webhook):
            print("[成功] Webhook 测试通过！")
        else:
            print("[错误] Webhook 测试失败，请检查 URL 是否正确")
    
    print("\n" + "=" * 50)
    print("配置完成！启动命令: python scripts/watchdog.py")
    print("=" * 50)


if __name__ == "__main__":
    setup()
