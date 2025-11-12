#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
运行所有测试
"""

import subprocess
import sys
import os

def run_test(test_file):
    """运行单个测试文件"""
    print(f"\n{'='*50}")
    print(f"运行测试: {test_file}")
    print('='*50)

    try:
        # 构建测试文件的完整路径
        test_path = os.path.join(os.path.dirname(__file__), test_file)

        # 运行测试文件
        result = subprocess.run([sys.executable, test_path],
                              capture_output=True, text=True,
                              cwd=os.path.dirname(__file__))

        # 输出结果
        print(result.stdout)
        if result.stderr:
            print("STDERR:", result.stderr)

        # 检查返回码
        if result.returncode == 0:
            print(f"✅ {test_file} 测试通过")
        else:
            print(f"❌ {test_file} 测试失败 (返回码: {result.returncode})")

        return result.returncode == 0
    except Exception as e:
        print(f"❌ 运行 {test_file} 时出错: {e}")
        return False

def main():
    """主函数"""
    print("开始运行所有测试...")

    # 测试文件列表
    test_files = [
        "test_article_processor.py",
        "test_mysql_saver.py",
        "test_scoring.py"
    ]

    # 运行所有测试
    passed = 0
    failed = 0

    for test_file in test_files:
        if run_test(test_file):
            passed += 1
        else:
            failed += 1

    # 输出总结
    print(f"\n{'='*50}")
    print("测试总结")
    print('='*50)
    print(f"通过: {passed}")
    print(f"失败: {failed}")
    print(f"总计: {passed + failed}")

    # 如果有测试失败，返回非零退出码
    if failed > 0:
        sys.exit(1)
    else:
        print("🎉 所有测试通过!")

if __name__ == "__main__":
    main()