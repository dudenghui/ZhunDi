#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
教育资讯每日观察系统 - 微信文章处理模块整合版
"""

import asyncio
import sys
import os

# 添加src目录到Python路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.core.news_generator import DailyEducationNews


async def main():
    """主函数"""
    try:
        # 创建资讯生成器
        news_generator = DailyEducationNews()

        # 运行生成器
        await news_generator.run()

    except KeyboardInterrupt:
        print("程序被用户中断")
    except Exception as e:
        print(f"程序运行出错: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    # 运行主程序
    asyncio.run(main())
