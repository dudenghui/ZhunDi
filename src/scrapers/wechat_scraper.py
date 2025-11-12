import requests
import aiohttp
import json
from typing import List, Dict, Any
from datetime import datetime, timedelta


class WeChatScraper:
    """微信公众号文章爬虫"""

    def __init__(self):
        self.base_url = "https://dqjxhmce.sealosbja.site"

    def get_wechat_accounts(self) -> List[Dict]:
        """获取公众号列表"""
        url = f"{self.base_url}/list?k=aZ6sHpicyB"
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
            return data.get("data", [])
        except Exception as e:
            print(f"获取公众号列表失败: {e}")
            return []

    async def get_articles_by_account_async(self, account_id: int, date_after: str, session: aiohttp.ClientSession) -> List[Dict]:
        """根据公众号ID获取文章"""
        url = f"{self.base_url}/api/query?k=aZ6sHpicyB&bid={account_id}&after={date_after}"
        try:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as response:
                response.raise_for_status()
                data = await response.json()
                return data.get("data", [])
        except Exception as e:
            print(f"获取公众号 {account_id} 的文章失败: {e}")
            return []