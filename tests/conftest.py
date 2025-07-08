#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
pytest配置文件
提供全局fixture和测试配置
"""

import pytest
import tempfile
import shutil
from pathlib import Path
import os
import sys

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "core"))

@pytest.fixture(scope="session")
def test_data_dir():
    """创建测试数据目录"""
    temp_dir = tempfile.mkdtemp(prefix="paper_summary_test_")
    yield Path(temp_dir)
    shutil.rmtree(temp_dir)

@pytest.fixture
def sample_papers_data():
    """提供样本论文数据"""
    return [
        {
            "Title": "深度学习在股票预测中的应用研究",
            "Keyword": ["深度学习", "股票预测", "机器学习", "时间序列", "神经网络"],
            "filename": "dl_stock_prediction.pdf"
        },
        {
            "Title": "基于LSTM的金融时间序列预测模型",
            "Keyword": ["LSTM", "金融时间序列", "预测模型", "递归神经网络"],
            "filename": "lstm_financial_prediction.pdf"
        },
        {
            "Title": "量化投资策略优化算法研究",
            "Keyword": ["量化投资", "策略优化", "算法交易", "投资组合"],
            "filename": "quant_investment_optimization.pdf"
        }
    ]

@pytest.fixture
def temp_directories():
    """创建临时目录用于测试"""
    temp_dir = tempfile.mkdtemp()
    papers_dir = Path(temp_dir) / "papers"
    summary_dir = Path(temp_dir) / "summary"
    
    papers_dir.mkdir(exist_ok=True)
    summary_dir.mkdir(exist_ok=True)
    
    # 创建测试文件
    test_paper = papers_dir / "test_paper.pdf"
    test_paper.write_text("Test paper content")
    
    test_summary = summary_dir / "test_summary.md"
    test_summary.write_text("# Test Summary\n\nThis is a test summary.")
    
    yield {
        "temp_dir": temp_dir,
        "papers_dir": papers_dir,
        "summary_dir": summary_dir,
        "test_paper": test_paper,
        "test_summary": test_summary
    }
    
    # 清理临时目录
    shutil.rmtree(temp_dir)

@pytest.fixture
def sample_markdown_content():
    """提供样本markdown内容"""
    return """# 深度学习在股票预测中的应用研究

## 关键词
- 深度学习
- 股票预测
- 机器学习
- 时间序列分析
- 神经网络

## 摘要
本研究探索了深度学习技术在股票价格预测中的应用效果。通过构建多层神经网络模型，我们分析了历史股价数据中的模式和趋势。

## 主要贡献
1. 提出了一种基于LSTM的股票预测模型
2. 实现了多因子特征融合算法
3. 在真实数据集上验证了模型的有效性

## 实验结果
实验结果表明，所提出的模型在预测精度上相比传统方法有显著提升。

## 结论
深度学习技术在股票预测领域具有广阔的应用前景。
"""

@pytest.fixture
def mock_api_response():
    """模拟API响应数据"""
    return {
        "choices": [
            {
                "message": {
                    "content": '["测试论文标题", ["关键词1", "关键词2", "关键词3"], "test_paper.pdf"]'
                }
            }
        ]
    }

# 测试配置
def pytest_configure(config):
    """pytest配置"""
    # 设置测试标记
    config.addinivalue_line(
        "markers", "unit: 标记单元测试"
    )
    config.addinivalue_line(
        "markers", "integration: 标记集成测试"
    )
    config.addinivalue_line(
        "markers", "slow: 标记慢速测试"
    )

# 测试收集配置
def pytest_collection_modifyitems(config, items):
    """修改测试收集行为"""
    # 为所有async测试添加asyncio标记
    for item in items:
        if "async" in item.name:
            item.add_marker(pytest.mark.asyncio) 