#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
运行PaperProcessor测试的脚本
"""

import subprocess
import sys
import os

def run_tests():
    """运行所有测试"""
    print("开始运行PaperProcessor测试...")
    print("=" * 50)
    
    # 检查是否安装了pytest
    try:
        import pytest
    except ImportError:
        print("错误: 未安装pytest，请先安装:")
        print("pip install pytest")
        return False
    
    # 运行测试
    cmd = [sys.executable, "-m", "pytest", "test_paper_processor.py", "-v"]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        print("测试输出:")
        print(result.stdout)
        
        if result.stderr:
            print("错误输出:")
            print(result.stderr)
        
        if result.returncode == 0:
            print("✅ 所有测试通过!")
            return True
        else:
            print("❌ 部分测试失败")
            return False
            
    except Exception as e:
        print(f"运行测试时发生错误: {e}")
        return False

def run_specific_test(test_name):
    """运行特定测试"""
    print(f"运行测试: {test_name}")
    print("=" * 50)
    
    cmd = [sys.executable, "-m", "pytest", f"test_paper_processor.py::{test_name}", "-v"]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        print("测试输出:")
        print(result.stdout)
        
        if result.stderr:
            print("错误输出:")
            print(result.stderr)
        
        return result.returncode == 0
        
    except Exception as e:
        print(f"运行测试时发生错误: {e}")
        return False

if __name__ == "__main__":
    if len(sys.argv) > 1:
        # 运行特定测试
        test_name = sys.argv[1]
        success = run_specific_test(test_name)
    else:
        # 运行所有测试
        success = run_tests()
    
    sys.exit(0 if success else 1) 