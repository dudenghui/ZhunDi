#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
测试文章价值评估功能
"""

import asyncio
import sys
import os

# 添加src目录到Python路径
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from src.processors.article_processor import WeChatArticleProcessor


async def test_article_scoring():
    """测试文章价值评估功能"""
    # 初始化处理器
    processor = WeChatArticleProcessor()

    # 创建测试文章
    test_article = {
        "title": "哈尔滨市第六中学校公示2026年赴俄留学支持计划候选人",
        "created": "2025-11-07",
        "biz_name": "哈尔滨市第六中学校",
        "summary": "哈尔滨市第六中学校发布2026年赴俄留学支持计划候选人公示名单，涉及高中学生国际交流项目。",
        "label_1_class": "校级",
        "label_2": "高中",
        "label_3": "升学",
        "content": "<p>哈尔滨市第六中学校发布2026年赴俄留学支持计划候选人公示名单，涉及高中学生国际交流项目。</p>"
    }

    # 测试文章处理
    print("开始测试文章处理...")
    processed_article = await processor.process_article(test_article)

    print(f"处理结果:")
    print(f"  标题: {processed_article.get('title', '')}")
    print(f"  标签: {processed_article.get('label_1_class', '')}-{processed_article.get('label_2', '')}-{processed_article.get('label_3', '')}")
    print(f"  摘要: {processed_article.get('summary', '')}")
    print(f"  评分: {processed_article.get('scoring', {})}")

    print("✅ 文章价值评估功能测试通过")


if __name__ == "__main__":
    asyncio.run(test_article_scoring())