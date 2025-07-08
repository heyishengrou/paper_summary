# 测试文档

本目录包含了论文处理器项目的完整测试套件，使用pytest框架进行测试。

## 📁 文件结构

```
tests/
├── README.md                    # 测试文档（本文件）
├── conftest.py                  # pytest配置文件和全局fixture
├── test_paper_processor.py      # 主要测试文件
├── run_tests.py                 # 测试运行器脚本
└── coverage_html/              # 代码覆盖率报告（运行测试后生成）
```

## 🧪 测试内容

### 1. 单元测试 (`TestPaperProcessor`)
- **初始化测试**: 验证不同模型（DeepSeek、Gemini）的初始化
- **文件管理**: 测试文件读取、文件夹扫描等功能
- **登录状态管理**: 测试登录状态的保存和检查
- **文件名预处理**: 测试特殊字符处理和文件名规范化
- **目录生成**: 测试AI模型生成论文目录信息
- **数据处理**: 测试JSON保存、重复检测等功能
- **异步操作**: 测试聊天响应、工作流程等异步功能

### 2. 工具函数测试 (`TestCatalogFunctions`)
- **文件读取**: 测试markdown文件读取功能
- **文件夹扫描**: 测试获取文件夹内容的功能
- **数据转换**: 测试原始数据转换为字典格式的功能

### 3. 集成测试 (`TestIntegration`)
- **端到端测试**: 测试完整的论文处理流程
- **真实环境模拟**: 在临时环境中测试实际工作流程

## 🚀 如何运行测试

### 方法1: 使用测试运行器 (推荐)

```bash
# 运行所有测试
python tests/run_tests.py

# 只运行单元测试
python tests/run_tests.py --type unit

# 只运行集成测试
python tests/run_tests.py --type integration

# 检查测试环境
python tests/run_tests.py --type check

# 运行特定测试
python tests/run_tests.py --test "test_init"
```

### 方法2: 直接使用pytest

```bash
# 运行所有测试
pytest tests/ -v

# 运行特定测试文件
pytest tests/test_paper_processor.py -v

# 运行特定测试类
pytest tests/test_paper_processor.py::TestPaperProcessor -v

# 运行特定测试方法
pytest tests/test_paper_processor.py::TestPaperProcessor::test_init_deepseek_model -v

# 生成覆盖率报告
pytest tests/ --cov=core --cov-report=html
```

## 📊 测试覆盖率

运行测试后，会生成代码覆盖率报告：
- **终端输出**: 显示总体覆盖率和缺失的行
- **HTML报告**: 在 `tests/coverage_html/index.html` 中查看详细报告

## 🔧 测试环境要求

### 必需依赖
```bash
pip install pytest>=7.0.0
pip install pytest-asyncio>=0.21.0
pip install pytest-mock>=3.10.0
pip install pytest-cov>=4.0.0
```

### 核心模块
- `paper_processor.py`: 主要的论文处理器类
- `catalog.py`: 目录生成相关功能
- 其他核心模块

## 🎯 测试策略

### 1. 模拟和Mock
- 使用`unittest.mock`模拟外部依赖（如OpenAI API、Playwright等）
- 创建临时文件和目录进行测试，避免影响真实环境
- 模拟异步操作和网络请求

### 2. 测试数据管理
- 使用pytest fixture提供测试数据
- 自动创建和清理临时测试环境
- 提供可重复使用的样本数据

### 3. 错误处理测试
- 测试各种异常情况（文件不存在、网络错误等）
- 验证错误处理逻辑的正确性
- 确保程序在异常情况下的健壮性

## 🐛 常见问题

### 1. 导入错误
如果遇到模块导入问题，检查：
- 是否正确安装了所有依赖
- Python路径是否正确设置
- 核心模块是否存在

### 2. 异步测试失败
- 确保安装了`pytest-asyncio`
- 检查异步测试是否正确标记了`@pytest.mark.asyncio`

### 3. 文件权限问题
- 确保测试用户有读写临时目录的权限
- 检查文件系统是否支持创建临时文件

## 📝 编写新测试

### 1. 单元测试示例
```python
def test_new_feature(self, mock_processor):
    """测试新功能"""
    # 准备测试数据
    test_data = "test input"
    
    # 执行测试
    result = mock_processor.new_method(test_data)
    
    # 验证结果
    assert result == "expected output"
```

### 2. 异步测试示例
```python
@pytest.mark.asyncio
async def test_async_feature(self, mock_processor):
    """测试异步功能"""
    with patch('module.external_api') as mock_api:
        mock_api.return_value = "mocked response"
        
        result = await mock_processor.async_method()
        
        assert result == "expected result"
```

### 3. 集成测试示例
```python
def test_integration_workflow(self, integration_setup):
    """测试集成工作流"""
    # 使用真实的文件系统和临时目录
    processor = PaperProcessor(model="test", api_key="test")
    processor.papers_folder = integration_setup["papers_dir"]
    
    # 执行完整流程
    result = processor.full_workflow()
    
    # 验证最终结果
    assert result is True
```

## 📈 持续集成

测试文件已配置为支持CI/CD流程：
- 所有测试都是自包含的，不依赖外部资源
- 使用临时目录，不会影响系统环境
- 提供详细的测试报告和覆盖率信息

## 🔍 调试测试

### 1. 详细输出
```bash
pytest tests/ -v -s  # -s显示print输出
```

### 2. 只运行失败的测试
```bash
pytest tests/ --lf  # --lf = last failed
```

### 3. 调试特定测试
```bash
pytest tests/test_paper_processor.py::TestPaperProcessor::test_specific_method -v -s --pdb
```

通过这个完整的测试套件，我们可以确保论文处理器的各个功能都能正常工作，并且在代码修改时能够及时发现问题。 