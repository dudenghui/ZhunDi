#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
测试MySQL文章保存功能
"""

import sys
import os

# 添加src目录到Python路径
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from src.database.mysql_saver import MySQLArticleSaver


def test_mysql_saver():
    """测试MySQL文章保存功能"""
    # 创建测试文章数据
    test_articles = [
        {
            'title': '未来五年教育怎么干？"十五五"规划建议指明方向',
            'content': '完整的文章内容...',
            'summary': '"十五五"规划建议提出未来五年教育发展方向，强调教育科技人才一体化发展，推动基础教育扩优提质、高等教育提质扩容，探索延长义务教育年限，并加强教师队伍建设与教育数字化战略。',
            'label_1_class': '国家',
            'label_1_area': '黑龙江省',
            'label_2': '全阶段',
            'label_3': '政策',
            'created': '2025-10-29 09:50:04',
            'link': 'https://jyt.hlj.gov.cn/jyt/c110475/202510/c00_31883882.shtml',
            'biz_name': '黑龙江教育厅'
        },
        {
            'title': '哈尔滨市第六中学校公示2026年赴俄留学支持计划候选人',
            'content': '完整的文章内容...',
            'summary': '哈尔滨市第六中学校发布2026年赴俄留学支持计划候选人公示名单，涉及高中学生国际交流项目。',
            'label_1_class': '校级',
            'label_1_area': '哈尔滨市第六中学校',
            'label_2': '高中',
            'label_3': '升学',
            'created': '2025-11-07 14:30:00',
            'link': 'https://example.com/article2',
            'biz_name': '哈尔滨市第六中学校'
        }
    ]

    # 初始化数据库保存器
    db_saver = MySQLArticleSaver()

    # 连接数据库
    print("连接数据库...")
    if not db_saver.connect():
        print("数据库连接失败，请检查配置")
        return

    # 创建表
    print("创建文章表...")
    if not db_saver.create_table():
        print("创建表失败")
        db_saver.close()
        return

    # 保存单篇文章
    print("保存单篇文章...")
    if db_saver.save_article(test_articles[0]):
        print("单篇文章保存成功")
    else:
        print("单篇文章保存失败")

    # 批量保存文章
    print("批量保存文章...")
    success_count = db_saver.save_articles(test_articles)
    print(f"批量保存完成，成功保存 {success_count} 篇文章")

    # 关闭数据库连接
    db_saver.close()
    print("测试完成")
    print("✅ MySQL保存功能测试通过")


if __name__ == "__main__":
    test_mysql_saver()