#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试运行器
提供便捷的测试运行接口
"""

import sys
import os
import pytest
from pathlib import Path

import warnings
warnings.filterwarnings("ignore", category=pytest.PytestAssertRewriteWarning)

# 添加项目路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "core"))

def run_all_tests():
    """运行所有测试"""
    print("🧪 开始运行所有测试...")
    
    # 测试参数
    pytest_args = [
        str(Path(__file__).parent),  # 测试目录
        "-v",                        # 详细输出
        "--tb=short",               # 短格式traceback
        "--color=yes",              # 彩色输出
        "--durations=10",           # 显示最慢的10个测试
        "--cov=core",               # 代码覆盖率
        "--cov-report=term-missing", # 显示缺失的覆盖行
        "--cov-report=html:tests/coverage_html",  # HTML覆盖率报告
    ]
    
    # 运行测试
    exit_code = pytest.main(pytest_args)
    
    if exit_code == 0:
        print("✅ 所有测试通过!")
        print("📊 查看 tests/coverage_html/index.html 获取详细的覆盖率报告")
    else:
        print("❌ 部分测试失败")
        sys.exit(exit_code)

def run_unit_tests():
    """只运行单元测试"""
    print("🧪 运行单元测试...")
    
    pytest_args = [
        str(Path(__file__).parent / "test_paper_processor.py::TestPaperProcessor"),
        "-v",
        "--tb=short",
        "--color=yes",
        "-m", "not slow"
    ]
    
    exit_code = pytest.main(pytest_args)
    if exit_code == 0:
        print("✅ 单元测试通过!")
    else:
        print("❌ 单元测试失败")
        sys.exit(exit_code)

def run_integration_tests():
    """只运行集成测试"""
    print("🧪 运行集成测试...")
    
    pytest_args = [
        str(Path(__file__).parent / "test_paper_processor.py::TestIntegration"),
        "-v",
        "--tb=short",
        "--color=yes",
    ]
    
    exit_code = pytest.main(pytest_args)
    if exit_code == 0:
        print("✅ 集成测试通过!")
    else:
        print("❌ 集成测试失败")
        sys.exit(exit_code)

def run_specific_test(test_name):
    """运行特定测试"""
    print(f"🧪 运行测试: {test_name}")
    
    pytest_args = [
        str(Path(__file__).parent),
        "-v",
        "--tb=short",
        "--color=yes",
        "-k", test_name
    ]
    
    exit_code = pytest.main(pytest_args)
    if exit_code == 0:
        print(f"✅ 测试 {test_name} 通过!")
    else:
        print(f"❌ 测试 {test_name} 失败")
        sys.exit(exit_code)

def check_test_environment():
    """检查测试环境"""
    print("🔍 检查测试环境...")
    
    # 检查必要的依赖
    required_packages = [
        'pytest',
        'pytest-asyncio',
        'pytest-mock',
        'pytest-cov'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"✅ {package} 已安装")
        except ImportError:
            missing_packages.append(package)
            print(f"❌ {package} 未安装")
    
    if missing_packages:
        print(f"\n⚠️  缺少以下依赖包：{', '.join(missing_packages)}")
        print("请运行以下命令安装：")
        print(f"pip install {' '.join(missing_packages)}")
        return False
    
    # 检查核心模块
    try:
        from paper_processor import PaperProcessor
        from catalog import read_md_file_as_string
        print("✅ 核心模块导入成功")
    except ImportError as e:
        print(f"❌ 核心模块导入失败: {e}")
        return False
    
    print("✅ 测试环境检查通过!")
    return True

def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="论文处理器测试运行器")
    parser.add_argument(
        "--type", 
        choices=["all", "unit", "integration", "check"],
        default="all",
        help="测试类型 (默认: all)"
    )
    parser.add_argument(
        "--test", 
        help="运行特定测试（使用pytest的-k选项）"
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="详细输出"
    )
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("🚀 论文处理器测试运行器")
    print("=" * 60)
    
    if args.type == "check":
        if not check_test_environment():
            sys.exit(1)
        return
    
    # 检查环境
    if not check_test_environment():
        sys.exit(1)
    
    print("\n" + "=" * 60)
    
    # 根据参数运行不同类型的测试
    if args.test:
        run_specific_test(args.test)
    elif args.type == "unit":
        run_unit_tests()
    elif args.type == "integration":
        run_integration_tests()
    else:
        run_all_tests()

if __name__ == "__main__":
    main() 