# Paper_Summary

这是一个可以批量帮你使用大模型帮你总结论文的包，目前支持的大模型只有deepseek，后续会更新其他的大模型

## 🚀 安装和依赖

### 核心依赖
```bash
pip install playwright openai python-dotenv pathlib
```

### 开发和测试依赖
```bash
pip install pytest>=7.0.0 pytest-asyncio>=0.21.0 pytest-mock>=3.10.0 pytest-cov>=4.0.0
```

### 初始化Playwright（首次使用）
```bash
playwright install
```

## 📁 项目结构
paper_summary2/
├── paper_processor.py # 核心处理器类
├── papers/ # 论文文件存放目录
├── summary/ # 生成的总结文件目录
├── papers_info.json # 论文信息目录
├── deepseek_login_state.json # 登录状态保存文件
├── pipline.py # 简化的批处理脚本
├── test_paper_processor.py # 测试文件
└── README.md # 项目说明文档

## 📖 快速开始

### 步骤1: 初始化处理器

```python
import asyncio
from paper_processor import PaperProcessor

# 创建处理器实例
processor = PaperProcessor(
    model="deepseek",  
    api_key="your_api_key_here",
    papers_folder="papers",      # 可选，默认为"papers"
    summary_folder="summary",    # 可选，默认为"summary"
    working_dir=None            # 可选，默认为当前目录
)
```

### 步骤2: 保存登录状态

```python
# 首次使用需要保存登录状态
await processor.save_login_state()
```

> **注意**: 这一步会打开浏览器窗口，请按提示完成登录，然后在终端按回车继续。


将你的PDF论文文件放入`papers`文件夹，然后运行：

```python
# 使用默认提示词进行批量处理
await processor.workflow()

# 或使用自定义提示词
custom_prompt = """
请详细分析这篇论文，重点关注：
1. 研究方法和实验设计
2. 主要发现和结论
3. 创新点和贡献
4. 相关的技术指标和数据
请以结构化的markdown格式输出。
"""
await processor.workflow(custom_prompt=custom_prompt)
```

这里默认的prompt是
```python
prompt = '请详细总结这份关于{file_path.name}的PDF文档，包括标题以及论文的关键信息，注意如果文章题目是英文则保留英文，如果中文则是中文，将文章中所用到的股票因子作为关键词，放在第一部分，之后提取关键信息、主要论点和任何重要的图表数据，并且需要保留重要的公式。请用清晰，简洁的结构化格式输出。整个文档要以markdown代码的形式生成'
```
如果不需要更改，则不需要传入prompt，直接运行`asyncio.run(processor.workflow())`即可

最终的结果会出存在`summary`文件夹中，`summary`的目录则在project下`papers_info.json`

## Step 4 添加单独一篇文章

如果想处理单独的一篇文章而不运行整个`papers`文件夹中的内容，可以运行
```python
asyncio.run(processor.add_article("path_to_your_article"))
```
这样会调用模型单独提取这一篇的文章，然后添加进`papers_info.json`的目录中，文章的总结也会被添加进`summary`中

### 步骤5: 与AI直接对话

```python
# 不上传文件的对话
response = await processor.chat_response(
    prompt="请解释什么是量化投资？"
)

# 上传文件并询问
response = await processor.chat_response(
    prompt="这篇论文的主要创新点是什么？", 
    file_path="path/to/paper.pdf"
)
```

### 完整工作流程示例

```python
import asyncio
from paper_processor import PaperProcessor

async def main():
    # 初始化
    processor = PaperProcessor(
        model="deepseek",
        api_key="your_deepseek_api_key"
    )
    
    # 首次使用：保存登录状态
    # await processor.save_login_state()
    
    # 检查登录状态
    if not processor.check_login_state():
        print("需要重新登录")
        await processor.save_login_state()
    
    # 批量处理papers文件夹中的所有论文
    success = await processor.workflow()
    
    if success:
        print("所有论文处理完成！")
        print("查看summary文件夹获取总结结果")
        print("查看papers_info.json获取目录信息")
    
if __name__ == "__main__":
    asyncio.run(main())
```

### 简化使用方式

如果你只想快速开始，可以直接运行提供的pipeline脚本：

```bash
python pipline.py

```

## 📋 输出格式

### 论文总结文件
- 位置: `summary/` 文件夹
- 格式: Markdown (.md)
- 内容: 结构化的论文摘要，包含关键词、主要观点、公式等

### 论文目录文件
- 文件名: `papers_info.json`
- 格式: JSON数组
- 结构示例:
```json
[
  {
    "Title": "论文标题",
    "Keyword": ["关键词1", "关键词2", "关键词3"],
    "filename": "原始文件名.pdf"
  }
]
```

## ⚠️ 注意事项

1. **文件命名**: 建议使用英文文件名，避免特殊字符
2. **网络连接**: 确保网络稳定，处理过程需要与AI服务通信
3. **API限制**: 注意API调用频率限制，大批量处理时可能需要适当延迟
4. **文件格式**: 目前主要支持PDF格式的论文文件
5. **登录状态**: 登录状态文件包含敏感信息，不要提交到版本控制系统

## 🔧 开发和测试

### 运行测试
```bash
# 运行所有测试
python run_tests.py
```


            


