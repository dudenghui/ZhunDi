import asyncio
import aiohttp
import webbrowser
import os
from typing import List, Dict, Any
from datetime import datetime, timedelta

from src.processors.article_processor import WeChatArticleProcessor
from src.scrapers.wechat_scraper import WeChatScraper
from src.database.mysql_saver import MySQLArticleSaver
from src.utils.helpers import save_articles_to_file


class DailyEducationNews:
    """每日教育资讯生成器 - LangChain 1.0 版本"""

    def __init__(self, openai_api_key: str | None = None):
        self.processor = WeChatArticleProcessor(openai_api_key)
        self.scraper = WeChatScraper()

    async def generate_daily_report(self, date_after: str | None = None) -> Dict[str, Any]:
        """生成每日报告"""
        if date_after is None:
            # 默认获取最近一天的文章
            date_after = (datetime.now() - timedelta(days=10)).strftime(r"%Y%m%d")

        print(f"开始处理 {date_after} 之后的教育资讯...")

        # 1. 获取公众号列表
        print("获取公众号列表...")
        accounts = self.scraper.get_wechat_accounts()
        print(f"找到 {len(accounts)} 个公众号")

        # 2. 获取所有文章
        all_articles = []
        async def get_article(account, session):
            print(f"获取公众号 {account.get('name')} 的文章...")
            articles = await self.scraper.get_articles_by_account_async(account["id"], date_after, session)
            if articles:
                all_articles.extend(articles)

        async with aiohttp.ClientSession() as session:
            tasks = [get_article(account, session) for account in accounts[:]]
            results = await asyncio.gather(*tasks, return_exceptions=True)

        print(f"共获取 {len(all_articles)} 篇文章")

        if not all_articles:
            return {"error": "未找到相关文章"}

        # 3. 处理文章
        print("处理文章中...")
        processed_articles = await self.processor.process_all_articles(all_articles[:])

        # 4. 筛选感兴趣的文章
        print("筛选感兴趣的文章...")
        interesting_articles = self.processor.filter_interesting_articles(processed_articles)
        print(f"筛选出 {len(interesting_articles)} 篇感兴趣的文章")

        # 5. 去重并筛选最重要的15篇文章
        print("去重并筛选最重要的文章...")
        final_articles = self.processor.deduplicate_and_rank_articles(interesting_articles, max_count=15)
        print(f"最终选择 {len(final_articles)} 篇文章")

        # 6. 生成每日资讯
        print("生成每日资讯...")
        combined_text = self.processor.combine_articles_text(final_articles)
        daily_news = await self.processor.generate_daily_news(combined_text)

        # 7. 保存所有处理后的文章到文件和数据库
        print("保存所有处理后的文章...")
        try:
            # 保存到文件
            filename = save_articles_to_file(processed_articles)

            # 保存到MySQL数据库
            try:
                db_saver = MySQLArticleSaver()
                if db_saver.connect():
                    db_saver.create_table()
                    # 保存所有文章（包含完整内容）
                    db_saver.save_articles(processed_articles)
                    db_saver.close()
            except Exception as db_error:
                print(f"保存文章到数据库失败: {db_error}")

        except Exception as e:
            print(f"保存文章到文件失败: {e}")

        return {
            "date": date_after,
            "total_articles": len(all_articles),
            "interesting_articles": len(interesting_articles),
            "final_articles": len(final_articles),
            "processed_articles": processed_articles,
            "daily_news": daily_news
        }

    def save_daily_news_to_html(self, daily_news: str, date: str) -> str:
        """保存每日资讯到HTML文件"""
        # 创建reports目录用于保存生成的HTML报告
        reports_dir = "reports"
        if not os.path.exists(reports_dir):
            os.makedirs(reports_dir)

        html_path = os.path.abspath(f"{reports_dir}/education_news_{date}.html")
        with open(html_path, "w", encoding="utf-8") as f:
            # 确保写入完整的HTML内容
            html_content = daily_news
            if not html_content.strip().startswith('<!DOCTYPE html'):
                # 如果不是完整的HTML，添加基本的HTML结构
                html_content = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>龙江教育每日观察 - {date}</title>
    <style>
        body {{ font-family: Arial, sans-serif; line-height: 1.6; max-width: 800px; margin: 0 auto; padding: 20px; }}
        h1 {{ color: #2c3e50; text-align: center; }}
        h2 {{ color: #34495e; border-bottom: 2px solid #3498db; padding-bottom: 5px; }}
        .article {{ margin: 20px 0; padding: 15px; border: 1px solid #ddd; border-radius: 5px; }}
        .tags {{ color: #e74c3c; font-weight: bold; }}
        .date {{ color: #7f8c8d; }}
        .summary {{ margin: 10px 0; }}
        .source {{ color: #3498db; }}
        a {{ color: #3498db; text-decoration: none; }}
        a:hover {{ text-decoration: underline; }}
    </style>
</head>
<body>
    <h1>龙江教育每日观察 - {date}</h1>
    <div>{html_content}</div>
</body>
</html>"""
            f.write(html_content)

        return html_path

    async def run(self, date_after: str | None = None):
        """运行每日教育资讯生成器"""
        try:
            # 生成日报
            result = await self.generate_daily_report(date_after)

            # 输出结果
            if "error" in result:
                print(f"错误: {result['error']}")
            else:
                print("=" * 50)
                print("每日教育资讯生成完成!")
                print(f"处理日期: {result['date']}")
                print(f"总文章数: {result['total_articles']}")
                print(f"感兴趣文章: {result['interesting_articles']}")
                print(f"最终选择文章: {result['final_articles']}")
                print("\n生成的资讯:")
                # print(result['daily_news'])

                # 保存结果到文件
                html_path = self.save_daily_news_to_html(result['daily_news'], result['date'])
                webbrowser.open(f"file://{html_path}")
                print("已自动用默认浏览器打开网页")
                print(f"\n结果已保存到 {html_path}")

                print("文章已保存到数据库（在generate_daily_report方法中）")
        except Exception as e:
            print(f"程序执行出错: {e}")
            import traceback
            traceback.print_exc()