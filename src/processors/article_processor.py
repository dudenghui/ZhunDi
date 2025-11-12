import asyncio
import json
from typing import List, Dict, Any
from datetime import datetime

# LangChain 1.0 导入方式
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_openai import ChatOpenAI
from pydantic import SecretStr

from src.core.config import API_CONFIG
from src.utils.parsers import CustomJSONOutputParser
from src.utils.helpers import html_to_markdown
from src.models.article import Article, ArticleScore


class WeChatArticleProcessor:
    """微信公众号文章处理器 - LangChain 1.0 版本"""

    def __init__(self, openai_api_key: str | None = None):
        api_key = openai_api_key or API_CONFIG['openai_api_key']
        self.llm = ChatOpenAI(
            api_key=SecretStr(api_key),
            base_url=API_CONFIG['openai_base_url'],
            model=API_CONFIG['openai_model'],
            streaming=True,
            temperature=0.1
        )

        # 初始化处理链
        self._setup_chains()

    def _setup_chains(self):
        """设置处理链 - 使用 LCEL (LangChain Expression Language)"""

        # 文章分析链 - 使用 LCEL
        article_analysis_template = """你是一个专业的教育信息整理助手。请对以下微信公众号文章内容进行分析处理：

【标题】：{title}
【内容】：{content}

请严格按照以下要求执行任务：

1. 生成摘要：
   - 用一段话概括文章的核心信息
   - 字数要求：不少于200字，不多于300字
   - 要求突出重点，语言简洁明了

2. 内容分类：
   - 请从以下预定义的分类标签中选择所有适用的分类
   - 一级标签（必选一个）：国家级、省级、市级、校级
   - 二级标签（必选一个）：小学、初中、高中、全学段
   - 三级标签（必选一个）：升学、政策、招生、招聘、素质教育
   - 标签必须严格从上述选项中选择，不要添加其他标签
   - 分类示例：
     * 小学+升学：小升初政策、小学升学考试等
     * 初中+政策：初中教育政策、教学改革等
     * 高中+招生：高中招生简章、录取分数线等
     * 小学+招聘：小学教师招聘、学校工作人员招聘等
    核心分类标签（三级适配框架）
    1) 一级：地域 / 层级维度（聚焦黑龙江及关联国家层）
        ◦ 国家（仅收录与中小学相关的国家级政策，如教育部中小学双减、科学教育文件）
        ◦ 省（核心：黑龙江教育厅发布的全省性中小学信息，如省中考政策、省冰雪教育通知）
        ◦ 市（黑龙江 13 地市 + 地区：哈尔滨、齐齐哈尔、牡丹江、大庆、佳木斯等，收录地市教育局中小学信息）
        ◦ 校（黑龙江中小学自主发布的信息：如学校课后服务安排、校园活动通知、学校招生简章等）
    级别判断指导（非常重要，请仔细阅读并严格遵守）：在分析文章时，请根据文章内容判断其所属级别和区域：
        - 国家级：涉及教育部、国家政策、全国性教育改革等，区域为"中国"
        - 省级：涉及省教育厅、省级政策、全省性教育活动等，区域为"黑龙江省"
        - 市级：涉及市教育局、市级政策、全市性教育通知等，区域为具体城市名如"哈尔滨市"、"齐齐哈尔市"等
        - 校级：涉及具体学校的通知、活动安排、校内事务、学校自主发布的招生信息等，区域为具体学校名称
    判断优先级（从高到低）：
        1. 如果文章内容明确提及具体学校的活动、通知、安排、入选名单等，则为校级，区域为学校名称
        2. 如果文章内容来自市教育局或涉及全市性教育事务，则为市级，区域为城市名称
        3. 如果文章内容来自省教育厅或涉及全省性教育事务，则为省级，区域为"黑龙江省"
        4. 如果文章内容来自教育部或涉及全国性教育政策，则为国家级，区域为"中国"

    2) 二级：学段维度（覆盖 K12 核心阶段）
        ◦ 小学（1-6 年级相关信息）
        ◦ 初中（7-9 年级相关信息，含中考关联内容）
        ◦ 高中（10-12 年级相关信息，含高考关联内容）
        ◦ 全学段（涵盖小学、初中、高中相关内容）
    3) 三级：场景维度（匹配用户核心需求）
        ◦ 升学（各学段升学相关：小学升初中划片、初中升高中录取、高中升学规划）
        ◦ 政策（各层级中小学政策：如省义务教育学籍管理、市校园安全政策、校管理制度）
        ◦ 招生（各学段招生：小学招生范围、初中招生报名、高中自主招生、学校插班生）
        ◦ 招聘（教师招聘：省教育厅中小学教师统考、市教育局教师招聘、学校代课教师招聘）
        ◦ 素质教育（含体育、运动、艺术、）

3. 内容筛选：
   - 站在一个学生或者家长的角度，执行严格的判断标准，只关注对学生和家长有用的信息，比如教师培训、学校招标等信息都没用
   - 感兴趣的内容包括：与小学、初中、高中相关的升学、政策、招生、招聘等教育资讯
   - 执行严格的判断标准，如果是感兴趣的内容，标注为"感兴趣"，否则标注为"不感兴趣"
   - 判断标准示例：
     * 感兴趣：升学政策、招生简章、录取分数线、教育改革、学校招聘信息等
     * 不感兴趣：教师培训通知、学校基建招标、行业会议通知等

特别注意：
- 学校自主发布的招生简章、活动通知、工作安排、入选名单等都属于校级
- 区域字段label_1_area必须填写准确的区域名称，如"哈尔滨市第六中学校"、"哈尔滨市"、"黑龙江省"、"中国"
- 对于省级内容，label_1_area必须填写"黑龙江省"，不能留空
- 对于市级内容，label_1_area必须填写具体城市名称，如"哈尔滨市"
- 对于校级内容，label_1_area必须填写具体学校名称，如"哈尔滨市第六中学校"
- 对于国家级内容，label_1_area必须填写"中国"

Please strictly follow the JSON format below, don't contain any other text:
{{
    "summary": "这里是生成的摘要",
    "label_1_class": "校级",
    "label_1_area": "哈尔滨市第六中学校",
    "label_2": "高中",
    "label_3": "升学",
    "filtrate": "感兴趣"
}}
"""

        self.article_analysis_prompt = ChatPromptTemplate.from_template(article_analysis_template)

        # 使用 LCEL 构建链
        self.article_analysis_chain = (
            self.article_analysis_prompt
            | self.llm
            | CustomJSONOutputParser()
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

        self.article_scoring_prompt = ChatPromptTemplate.from_template(article_scoring_template)

        self.article_scoring_chain = (
            self.article_scoring_prompt
            | self.llm
            | CustomJSONOutputParser()
        )

        # 每日资讯生成链 - 使用 LCEL
        daily_news_template = """你是一名专业的教育资讯编辑，负责根据提供的教育相关信息撰写"龙江教育每日观察"。

# 输入内容：
{combined_articles}

# 你的任务：
1. 仔细阅读所有输入的教育资讯
2. 去除重复或相似的内容，确保每条资讯都是独特的
3. 选择最重要、最有价值的资讯（最多15条）
4. 按照指定格式重新整理和排版这些资讯

# 内容筛选标准：
- 优先选择与升学、政策相关的内容
- 优先选择影响范围广、时效性强的资讯
- 去除重复或内容相似的资讯
- 确保每条资讯都有独特价值
- 确保内容来源的多样性（避免过多文章来自同一公众号）
- 确保不同级别的均衡分布（国家级、省级、市级、校级）

# 输出要求：
- 生成结构良好的HTML格式内容，层次分明，美观易读
- 最多输出15条资讯
- 每条资讯都要包含以下要素：
  1. 级别：国家、省、市、校（根据资讯内容判断）
  2. 三级标签：按层级-学段-场景的三级结构显示，同时结合区域信息（如：哈尔滨市第六中学校-高中-升学）
  3. 发布时间：资讯的发布时间
  4. 文章标题：资讯的标题
  5. 资讯简介：50字以上100字以内的核心内容概括
  6. 信息来源：来源公众号名称和原文链接（链接必须是可点击的HTML链接）

# 级别判断标准：
- 国家级：涉及教育部、国家政策等
- 省级：涉及省教育厅、省级政策等
- 市级：涉及市教育局、市级政策等
- 校级：涉及具体学校的通知、活动等

# 标签格式规范（非常重要）：
- 对于校级资讯：使用【学校名称-学段-场景】格式，如【哈尔滨市第六中学校-高中-升学】
- 对于市级资讯：使用【城市名称-学段-场景】格式，如【哈尔滨市-高中-政策】
- 对于省级资讯：使用【省份名称-学段-场景】格式，如【黑龙江省-初中-升学】
- 对于国家级资讯：使用【国家级-学段-场景】格式，如【国家级-高中-政策】

特别注意：
- 省级资讯必须显示具体省份名称，如"黑龙江省"，而不是"省级"
- 所有标签必须结合区域信息，确保准确反映文章来源

# HTML格式要求：
- 使用<h1>标签作为主标题"龙江教育每日观察"
- 使用<h2>标签标识不同级别（如【国家级】、【省级】、【市级】、【校级】等）
- 使用<div>或<p>标签组织每条资讯的内容
- 链接必须使用<a>标签，格式为：<a href="链接地址" target="_blank">查看原文</a>
- 适当使用CSS样式使页面美观（如字体、颜色、间距等）
- 不要包含任何JavaScript代码
- 不要使用任何可能引起安全问题的HTML标签

# 输出格式示例：
```
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>龙江教育每日观察</title>
    <style>
        body {{ font-family: Arial, sans-serif; line-height: 1.6; max-width: 800px; margin: 0 auto; padding: 20px; }}
        h1 {{ color: #2c3e50; text-align: center; }}
        h2 {{ color: #34495e; border-bottom: 2px solid #3498db; padding-bottom: 5px; }}
        .article {{ margin: 20px 0; padding: 15px; border: 1px solid #ddd; border-radius: 5px; }}
        .tags {{ color: #e74c3c; font-weight: bold; }}
        .date {{ color: #7f8c8d; }}
        .title {{ font-weight: bold; margin: 5px 0; }}
        .summary {{ margin: 10px 0; }}
        .source {{ color: #3498db; }}
        a {{ color: #3498db; text-decoration: none; }}
        a:hover {{ text-decoration: underline; }}
    </style>
</head>
<body>
    <h1>龙江教育每日观察</h1>

    <div class="article">
        <h2>【国家级】</h2>
        <div class="tags">【国家级-高中-政策】</div>
        <div class="date">📅 2025-11-06</div>
        <div class="title">教育部发布加强中小学心理健康教育工作通知</div>
        <div class="summary">教育部发布重要通知，要求各地加强中小学心理健康教育工作，明确提出要将心理健康教育纳入学校整体规划，配备专职心理教师，定期开展心理测评和干预。</div>
        <div class="source">📰 信息来源：微言教育 <a href="https://example.com" target="_blank">查看原文</a></div>
    </div>

    <div class="article">
        <h2>【校级】</h2>
        <div class="tags">【哈尔滨市第六中学校-高中-升学】</div>
        <div class="date">📅 2025-11-07</div>
        <div class="title">哈尔滨市第六中学校公示2026年赴俄留学支持计划候选人</div>
        <div class="summary">哈尔滨市第六中学校发布2026年赴俄留学支持计划候选人公示名单，涉及高中学生国际交流项目。</div>
        <div class="source">📰 信息来源：哈尔滨市第六中学校 <a href="https://example.com" target="_blank">查看原文</a></div>
    </div>
</body>
</html>

请根据以上要求和示例，整理并输出教育资讯：
"""

        self.daily_news_prompt = ChatPromptTemplate.from_template(daily_news_template)

        self.daily_news_chain = (
            self.daily_news_prompt
            | self.llm
            | StrOutputParser()
        )

    def html_to_markdown(self, html_content: str) -> str:
        """HTML转Markdown"""
        return html_to_markdown(html_content)

    async def process_article(self, article: Dict) -> Dict:
        """处理单篇文章"""
        try:
            # 转换内容格式
            content_md = self.html_to_markdown(article.get("content", ""))

            # 分析文章内容 - 使用新的 LCEL 链
            analysis_result = await self.article_analysis_chain.ainvoke({
                "title": article.get("title", ""),
                "content": content_md[:4000]  # 限制内容长度
            })

            # 合并结果
            processed_article = {
                **article,
                **analysis_result,
                "content_markdown": content_md
            }

            # 评估文章价值 - 使用新的 LCEL 链
            try:
                scoring_result = await self.article_scoring_chain.ainvoke({
                    "title": article.get("title", ""),
                    "created": article.get("created", ""),
                    "biz_name": article.get("biz_name", ""),
                    "summary": processed_article.get("summary", ""),
                    "label_1_class": processed_article.get("label_1_class", ""),
                    "label_2": processed_article.get("label_2", ""),
                    "label_3": processed_article.get("label_3", "")
                })
                processed_article["scoring"] = scoring_result
            except Exception as scoring_error:
                print(f"评估文章价值失败 {article.get('title', '')}: {scoring_error}")
                processed_article["scoring"] = {
                    "timeliness_score": 0,
                    "importance_score": 0,
                    "category_score": 0,
                    "quality_score": 0,
                    "authority_score": 0,
                    "total_score": 0
                }

            print(f"处理文章 来源:{article.get('biz_name', '')}, {article.get('title', '')} 完成,标签：{processed_article.get('label_1_area', '')}-{processed_article.get('label_2', '')}-{processed_article.get('label_3', '')},{processed_article.get('filtrate')},得分：{processed_article.get('scoring', {}).get('total_score', 0)}")
            return processed_article

        except Exception as e:
            print(f"处理文章失败 {article.get('title', '')}: {e}")
            return {
                **article,
                "summary": "",
                "label_1_class": "未知级别",
                "label_1_area": "未知区域",
                "label_2": "未知学段",
                "label_3": "未知场景",
                "filtrate": "不感兴趣",
                "scoring": {
                    "timeliness_score": 0,
                    "importance_score": 0,
                    "category_score": 0,
                    "quality_score": 0,
                    "authority_score": 0,
                    "total_score": 0
                }
            }

    async def process_all_articles(self, articles: List[Dict]) -> List[Dict]:
        """批量处理文章"""
        tasks = [self.process_article(article) for article in articles]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # 过滤掉异常结果
        processed_articles = []
        for result in results:
            if isinstance(result, dict) and result.get("title"):
                processed_articles.append(result)

        return processed_articles

    def filter_interesting_articles(self, articles: List[Dict]) -> List[Dict]:
        """筛选感兴趣的文章"""
        return [article for article in articles if article.get("filtrate") == "感兴趣"]

    def deduplicate_and_rank_articles(self, articles: List[Dict], max_count: int = 15) -> List[Dict]:
        """去重并筛选最重要的文章"""
        if not articles:
            return []

        # 1. 去重：基于标题相似度
        unique_articles = []
        seen_titles = set()

        for article in articles:
            title = article.get('title', '').strip()
            # 简单的去重逻辑：检查标题是否已经存在（忽略大小写和空格）
            title_key = title.lower().strip()
            if title_key not in seen_titles and title:
                unique_articles.append(article)
                seen_titles.add(title_key)

        # 2. 分组：按来源和级别分组
        source_groups = {}  # 按来源分组
        level_groups = {}   # 按级别分组

        for article in unique_articles:
            # 按来源分组
            source = article.get('biz_name', '未知来源')
            if source not in source_groups:
                source_groups[source] = []
            source_groups[source].append(article)

            # 按级别分组（根据一级标签判断）
            level = article.get('label_1_class', '未知级别')
            if level not in level_groups:
                level_groups[level] = []
            level_groups[level].append(article)

        # 3. 均衡选择：确保来源和级别的多样性
        selected_articles = []
        selected_sources = set()
        selected_levels = set()

        # 使用文章价值评分进行排序
        def rank_article_by_score(article):
            # 使用AI评估的总分
            scoring = article.get('scoring', {})
            total_score = scoring.get('total_score', 0)
            return total_score

        # 按评分排序
        unique_articles.sort(key=lambda x: rank_article_by_score(x), reverse=True)

        # 均衡选择算法
        max_per_source = max(1, max_count // len(source_groups)) if source_groups else 1
        max_per_level = max(1, max_count // len(level_groups)) if level_groups else 1

        source_counts = {source: 0 for source in source_groups}
        level_counts = {level: 0 for level in level_groups}

        # 循环选择文章，直到达到最大数量
        attempts = 0
        max_attempts = len(unique_articles) * 2

        while len(selected_articles) < max_count and attempts < max_attempts:
            for article in unique_articles:
                if article in selected_articles:
                    continue

                source = article.get('biz_name', '未知来源')
                # 确定文章级别
                level = article.get('label_1_class', '未知级别')

                # 检查是否超过来源和级别的限制
                if (source_counts.get(source, 0) < max_per_source and
                    level_counts.get(level, 0) < max_per_level):
                    selected_articles.append(article)
                    source_counts[source] = source_counts.get(source, 0) + 1
                    level_counts[level] = level_counts.get(level, 0) + 1

                    # 如果已达到目标数量，退出循环
                    if len(selected_articles) >= max_count:
                        break

            attempts += 1

            # 如果一轮下来没有添加新文章，放宽限制
            if attempts % len(unique_articles) == 0:
                max_per_source += 1
                max_per_level += 1

        # 如果还没达到最大数量，继续从剩余文章中选择
        if len(selected_articles) < max_count:
            for article in unique_articles:
                if article not in selected_articles and len(selected_articles) < max_count:
                    selected_articles.append(article)

        return selected_articles

    def combine_articles_text(self, articles: List[Dict]) -> str:
        """合并文章内容"""
        combined = []
        for article in articles:
            # 确保链接是完整的URL
            link = article.get('link', '')
            if link and not link.startswith('http'):
                link = f"https://mp.weixin.qq.com/s?__biz={article.get('biz', '')}&mid={article.get('mid', '')}"

            # 构建三级标签，优先使用label_1_area作为区域信息
            label_1_class = article.get('label_1_class', '未知级别')
            label_1_area = article.get('label_1_area', '')
            label_2 = article.get('label_2', '未知学段')
            label_3 = article.get('label_3', '未知场景')

            # 根据级别和区域信息构建标签
            if label_1_class == '校级' and label_1_area:
                full_label = f"{label_1_area}-{label_2}-{label_3}"
            elif label_1_class == '市级' and label_1_area:
                full_label = f"{label_1_area}-{label_2}-{label_3}"
            elif label_1_class == '省级' and label_1_area:
                full_label = f"{label_1_area}-{label_2}-{label_3}"
            elif label_1_class == '国家级':
                full_label = f"国家级-{label_2}-{label_3}"
            else:
                full_label = f"{label_1_class}-{label_2}-{label_3}"

            article_text = f"""
标题: {article.get('title', '')}
公众号: {article.get('biz_name', '')}
发布时间: {article.get('created', '')}
三级标签: {full_label}
摘要: {article.get('summary', '')}
链接: {link}
"""
            combined.append(article_text)

        return "\n".join(combined)

    async def generate_daily_news(self, combined_text: str) -> str:
        """生成每日资讯"""
        try:
            return await self.daily_news_chain.ainvoke({"combined_articles": combined_text})
        except Exception as e:
            print(f"生成每日资讯时出错: {e}")
            # 返回一个默认的HTML模板
            return f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>龙江教育每日观察</title>
    <style>
        body {{ font-family: Arial, sans-serif; line-height: 1.6; max-width: 800px; margin: 0 auto; padding: 20px; }}
        h1 {{ color: #2c3e50; text-align: center; }}
        .error {{ color: #e74c3c; text-align: center; margin: 50px 0; }}
    </style>
</head>
<body>
    <h1>龙江教育每日观察</h1>
    <div class="error">
        <p>抱歉，暂时无法生成资讯内容。</p>
        <p>错误信息: {str(e)[:100]}...</p>
    </div>
</body>
</html>"""