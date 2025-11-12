#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
测试文章处理器功能
"""

import asyncio
import sys
import os

# 添加src目录到Python路径
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from src.processors.article_processor import WeChatArticleProcessor


async def test_article_processor():
    """测试文章处理器功能"""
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

    # 测试文章价值评估链
    print("\n开始测试文章价值评估...")
    try:
        from src.core.config import API_CONFIG
        from langchain_core.prompts import ChatPromptTemplate
        from src.utils.parsers import CustomJSONOutputParser
        from langchain_openai import ChatOpenAI
        from pydantic import SecretStr

        llm = ChatOpenAI(
            api_key=SecretStr(API_CONFIG['openai_api_key']),
            base_url=API_CONFIG['openai_base_url'],
            model=API_CONFIG['openai_model'],
            streaming=True,
            temperature=0.1
        )

        # 文章价值评估链 - 使用 LCEL
        article_scoring_template = """你是一个专业的教育资讯评估专家。请根据以下标准对教育相关文章进行价值评分：

# 输入内容：
标题: {title}
发布时间: {created}
公众号: {biz_name}
摘要: {summary}
三级标签: {label_1_class}-{label_2}-{label_3}

# 评分标准：
1. 时效性 (最高20分)
   - 发布时间在1天内：20分
   - 发布时间在1-3天内：15分
   - 发布时间在3-7天内：10分
   - 发布时间在7-30天内：5分
   - 发布时间超过30天：0分

2. 重要性 (最高30分)
   - 国家级：30分
   - 省级：25分
   - 市级：20分
   - 校级：15分

3. 分类价值 (最高20分)
   - 升学：20分
   - 招生：20分
   - 政策：15分
   - 招聘：10分
   - 素质教育：5分

4. 内容质量 (最高20分)
   - 摘要长度适中(50-150字)：20分
   - 摘要长度较短(20-50字)：10分
   - 摘要长度较长(150字以上)：15分
   - 摘要为空：0分

5. 来源权威性 (最高10分)
   - 官方教育部门公众号：10分
   - 知名学校公众号：8分
   - 其他教育相关公众号：5分
   - 未知来源：2分

请根据以上标准计算文章的总分(满分100分)，并输出严格的JSON格式：

```
{{
    "timeliness_score": 时效性得分,
    "importance_score": 重要性得分,
    "category_score": 分类价值得分,
    "quality_score": 内容质量得分,
    "authority_score": 来源权威性得分,
    "total_score": 总分
}}
```

只输出JSON，不要包含其他内容。"""

        article_scoring_prompt = ChatPromptTemplate.from_template(article_scoring_template)
        article_scoring_chain = (
            article_scoring_prompt
            | llm
            | CustomJSONOutputParser()
        )

        scoring_result = await article_scoring_chain.ainvoke({
            "title": test_article["title"],
            "created": test_article["created"],
            "biz_name": test_article["biz_name"],
            "summary": processed_article.get("summary", ""),
            "label_1_class": processed_article.get("label_1_class", ""),
            "label_2": processed_article.get("label_2", ""),
            "label_3": processed_article.get("label_3", "")
        })
        print(f"评估结果: {scoring_result}")
        print("✅ 文章处理器功能测试通过")
    except Exception as e:
        print(f"评估失败: {e}")
        print("❌ 文章处理器功能测试失败")


if __name__ == "__main__":
    asyncio.run(test_article_processor())