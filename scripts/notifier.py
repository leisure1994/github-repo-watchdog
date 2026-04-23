#!/usr/bin/env python3
"""
Feishu Webhook Notifier
Pushes formatted messages to Feishu group/individual via webhook.
"""

import json
import requests


class FeishuNotifier:
    def __init__(self, webhook_url):
        self.webhook_url = webhook_url
        self.enabled = bool(webhook_url and webhook_url.startswith("http"))

    def send(self, text, title=None):
        """Send a plain text message to Feishu."""
        if not self.enabled:
            print(f"[NOTIFY-SKIPPED] No webhook configured")
            print(f"  Message: {text[:100]}...")
            return False

        payload = {
            "msg_type": "text",
            "content": {
                "text": text
            }
        }

        if title:
            # Rich card format
            payload = {
                "msg_type": "interactive",
                "card": {
                    "header": {
                        "title": {
                            "tag": "plain_text",
                            "content": title
                        },
                        "template": "blue"
                    },
                    "elements": [
                        {
                            "tag": "div",
                            "text": {
                                "tag": "lark_md",
                                "content": text
                            }
                        }
                    ]
                }
            }

        try:
            r = requests.post(
                self.webhook_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=15
            )
            if r.status_code == 200:
                result = r.json()
                if result.get("code") == 0:
                    print(f"[NOTIFY-OK] Feishu message sent")
                    return True
                else:
                    print(f"[NOTIFY-FAIL] Feishu error: {result}")
                    return False
            else:
                print(f"[NOTIFY-FAIL] HTTP {r.status_code}: {r.text[:200]}")
                return False
        except Exception as e:
            print(f"[NOTIFY-ERROR] {e}")
            return False

    def send_markdown(self, title, content):
        """Send an interactive card with markdown content."""
        if not self.enabled:
            print(f"[NOTIFY-SKIPPED] No webhook configured")
            return False

        payload = {
            "msg_type": "interactive",
            "card": {
                "header": {
                    "title": {
                        "tag": "plain_text",
                        "content": title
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

        try:
            r = requests.post(
                self.webhook_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=15
            )
            if r.status_code == 200:
                result = r.json()
                if result.get("code") == 0:
                    print(f"[NOTIFY-OK] Feishu card sent")
                    return True
                else:
                    print(f"[NOTIFY-FAIL] Feishu error: {result}")
                    return False
            else:
                print(f"[NOTIFY-FAIL] HTTP {r.status_code}")
                return False
        except Exception as e:
            print(f"[NOTIFY-ERROR] {e}")
            return False
