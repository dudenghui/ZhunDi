import os
import json
from datetime import datetime
from typing import List, Dict, Any


def save_articles_to_file(articles: List[Dict[str, Any]], directory: str = "processed_articles") -> str:
    """保存文章到JSON文件"""
    # 创建保存目录
    if not os.path.exists(directory):
        os.makedirs(directory)

    # 生成文件名
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{directory}/processed_articles_{timestamp}.json"

    # 保存所有处理后的文章（去除content和content_markdown字段）
    articles_to_save = []
    for article in articles:
        # 创建一个不包含content和content_markdown的新字典
        article_copy = article.copy()
        article_copy.pop('content', None)
        article_copy.pop('content_markdown', None)
        articles_to_save.append(article_copy)

    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(articles_to_save, f, ensure_ascii=False, indent=2)

    print(f"所有处理后的文章已保存到: {filename}")
    return filename


def html_to_markdown(html_content: str) -> str:
    """HTML转Markdown"""
    if not html_content:
        return ""

    try:
        import html2text
        converter = html2text.HTML2Text()
        converter.ignore_links = False
        converter.ignore_images = False
        return converter.handle(html_content)
    except ImportError:
        print("未安装html2text库，无法转换HTML到Markdown")
        return html_content