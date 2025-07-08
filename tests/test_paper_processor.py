#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
论文处理器测试文件
测试PaperProcessor类的各种功能和方法
"""

import pytest
import pytest_asyncio
import asyncio
import os
import json
import tempfile
import shutil
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock, AsyncMock, mock_open

# 添加系统路径以便导入核心模块
import sys
sys.path.insert(0, str(Path(__file__).parent.parent / "core"))

from paper_processor import PaperProcessor
from catalog import read_md_file_as_string, get_files_in_folder_simple, transform_data_to_dicts


class TestPaperProcessor:
    """测试PaperProcessor类的各种功能"""
    
    @pytest.fixture
    def mock_processor(self):
        """创建一个模拟的PaperProcessor实例"""
        with patch('paper_processor.OpenAI'):
            processor = PaperProcessor(
                model="deepseek",
                api_key=os.getenv("DEEPSEEK_API_KEY")
            )
            return processor
    
    @pytest.fixture
    def temp_directories(self):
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
    
    def test_init_deepseek_model(self):
        """测试DeepSeek模型初始化"""
        with patch('paper_processor.OpenAI') as mock_openai:
            processor = PaperProcessor(
                model="deepseek",
                api_key="test_api_key"
            )
            
            assert processor.model == "deepseek"
            assert processor.api_key == "test_api_key"
            assert processor.page_url == "https://chat.deepseek.com/"
            assert processor.api_base_url == "https://api.deepseek.com"
            mock_openai.assert_called_once()
    
    def test_init_gemini_model(self):
        """测试Gemini模型初始化"""
        processor = PaperProcessor(
            model="gemini",
            api_key="test_api_key"
        )
        
        assert processor.model == "gemini"
        assert processor.api_key == "test_api_key"
        assert processor.page_url == "https://gemini.google.com/app"
        assert processor.api_base_url is None
        assert processor.client is None
    
    def test_get_paper_files(self, mock_processor, temp_directories):
        """测试获取论文文件列表"""
        # 修改处理器的路径指向临时目录
        mock_processor.papers_folder = temp_directories["papers_dir"]
        
        files = mock_processor.get_paper_files()
        assert len(files) == 1
        assert files[0].name == "test_paper.pdf"
    
    def test_get_paper_files_nonexistent_folder(self, mock_processor):
        """测试获取不存在文件夹的论文文件"""
        mock_processor.papers_folder = Path("/nonexistent/path")
        
        files = mock_processor.get_paper_files()
        assert files == []
    
    def test_get_summary_files(self, mock_processor, temp_directories):
        """测试获取总结文件列表"""
        # 修改处理器的路径指向临时目录
        mock_processor.summary_folder = temp_directories["summary_dir"]
        
        files = mock_processor.get_summary_files()
        assert len(files) == 1
        assert files[0].name == "test_summary.md"
    
    def test_read_file_content_success(self, mock_processor, temp_directories):
        """测试成功读取文件内容"""
        content = mock_processor.read_file_content(temp_directories["test_summary"])
        assert content == "# Test Summary\n\nThis is a test summary."
    
    def test_read_file_content_failure(self, mock_processor):
        """测试读取不存在文件的情况"""
        content = mock_processor.read_file_content("/nonexistent/file.txt")
        assert content is None
    
    def test_check_login_state_exists(self, mock_processor, temp_directories):
        """测试检查登录状态文件存在的情况"""
        # 创建模拟的登录状态文件
        state_file = Path(temp_directories["temp_dir"]) / "deepseek_login_state.json"
        state_file.write_text('{"cookies": []}')
        mock_processor.state_file = state_file
        
        assert mock_processor.check_login_state() is True
    
    def test_check_login_state_not_exists(self, mock_processor):
        """测试检查登录状态文件不存在的情况"""
        mock_processor.state_file = Path("/nonexistent/state.json")
        assert mock_processor.check_login_state() is False
    
    
    def test_preprocess_filenames_nonexistent_folder(self, mock_processor):
        """测试对不存在文件夹的文件名预处理"""
        result = mock_processor.preprocess_filenames_in_folder("/nonexistent/path")
        assert result is False
    
    @patch('paper_processor.OpenAI')
    def test_generate_catalog_info(self, mock_openai, mock_processor, temp_directories):
        """测试生成目录信息"""
        # 模拟OpenAI客户端响应
        mock_client = Mock()
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = '["Test Title", ["keyword1", "keyword2"], "test_file.pdf"]'
        mock_client.chat.completions.create.return_value = mock_response
        mock_processor.client = mock_client
        
        result = mock_processor.generate_catalog_info(temp_directories["test_summary"])
        
        assert result == ["Test Title", ["keyword1", "keyword2"], "test_file.pdf"]
    
    def test_save_catalog_json(self, mock_processor, temp_directories):
        """测试保存目录JSON文件"""
        catalog_data = [
            {"Title": "Test Paper", "Keyword": ["test"], "filename": "test.pdf"}
        ]
        
        output_file = Path(temp_directories["temp_dir"]) / "test_catalog.json"
        result = mock_processor.save_catalog_json(catalog_data, str(output_file))
        
        assert result is True
        assert output_file.exists()
        
        # 验证内容
        with open(output_file, 'r', encoding='utf-8') as f:
            saved_data = json.load(f)
        assert saved_data == catalog_data
    
    def test_save_catalog_json_failure(self, mock_processor):
        """测试保存JSON文件失败的情况"""
        catalog_data = [{"Title": "Test"}]
        result = mock_processor.save_catalog_json(catalog_data, "/invalid/path/file.json")
        assert result is False
    
    
    @pytest.mark.asyncio
    async def test_chat_response_without_file(self, mock_processor):
        """测试不上传文件的聊天响应"""
        with patch.object(mock_processor, 'client') as mock_client:
            mock_response = Mock()
            mock_response.choices = [Mock()]
            mock_response.choices[0].message.content = "Test response"
            mock_client.chat.completions.create.return_value = mock_response
            
            result = await mock_processor.chat_response("Test prompt")
            assert result is not None
    
    @pytest.mark.asyncio
    async def test_workflow_complete(self, mock_processor, temp_directories):
        """测试完整的工作流程"""
        # 设置临时目录
        mock_processor.papers_folder = temp_directories["papers_dir"]
        mock_processor.summary_folder = temp_directories["summary_dir"]
        
        # 模拟各个方法
        with patch.object(mock_processor, 'preprocess_filenames_in_folder', return_value=True), \
             patch.object(mock_processor, 'process_all_papers', return_value={"test_paper.pdf": "success"}), \
             patch.object(mock_processor, 'generate_all_catalogs', return_value=[]), \
             patch.object(mock_processor, 'save_catalog_json', return_value=True):
            
            result = await mock_processor.workflow()
            assert result is True


class TestCatalogFunctions:
    """测试catalog.py模块的独立函数"""
    
    def test_read_md_file_as_string_success(self, temp_directories):
        """测试成功读取markdown文件"""
        content = read_md_file_as_string(temp_directories["test_summary"])
        assert content == "# Test Summary\n\nThis is a test summary."
    
    def test_read_md_file_as_string_failure(self):
        """测试读取不存在文件的情况"""
        content = read_md_file_as_string("/nonexistent/file.md")
        assert content is None
    
    def test_get_files_in_folder_simple_success(self, temp_directories):
        """测试获取文件夹中的文件列表"""
        files = get_files_in_folder_simple(temp_directories["papers_dir"])
        assert len(files) == 1
        assert "test_paper.pdf" in files[0]
    
    def test_get_files_in_folder_simple_failure(self):
        """测试获取不存在文件夹的文件列表"""
        files = get_files_in_folder_simple("/nonexistent/path")
        assert files == []
    
    def test_transform_data_to_dicts_success(self):
        """测试数据转换为字典格式"""
        raw_data = [
            ["Title 1", ["keyword1", "keyword2"], "file1.pdf"],
            ["Title 2", ["keyword3", "keyword4"], "file2.pdf"]
        ]
        
        result = transform_data_to_dicts(raw_data)
        
        assert len(result) == 2
        assert result[0]["Title"] == "Title 1"
        assert result[0]["Keyword"] == ["keyword1", "keyword2"]
        assert result[0]["filename"] == "file1.pdf"
    
    def test_transform_data_to_dicts_invalid_format(self):
        """测试转换格式不正确的数据"""
        raw_data = [
            ["Title 1", ["keyword1"]],  # 缺少filename
            ["Title 2", ["keyword2"], "file2.pdf"]  # 正确格式
        ]
        
        result = transform_data_to_dicts(raw_data)
        
        assert len(result) == 1  # 只有一个正确格式的项目
        assert result[0]["Title"] == "Title 2"


class TestIntegration:
    """集成测试"""
    
    @pytest.fixture
    def integration_setup(self):
        """设置集成测试环境"""
        temp_dir = tempfile.mkdtemp()
        project_dir = Path(temp_dir) / "test_project"
        project_dir.mkdir()
        
        # 创建必要的目录结构
        data_dir = project_dir / "data"
        data_dir.mkdir()
        
        papers_dir = data_dir / "papers"
        papers_dir.mkdir()
        
        summary_dir = data_dir / "summary"
        summary_dir.mkdir()
        
        # 创建测试文件
        test_paper = papers_dir / "integration_test.txt"
        test_paper.write_text("Test paper for integration")
        
        yield {
            "temp_dir": temp_dir,
            "project_dir": project_dir,
            "papers_dir": papers_dir,
            "summary_dir": summary_dir,
            "test_paper": test_paper
        }
        
        # 清理
        shutil.rmtree(temp_dir)
    


if __name__ == "__main__":
    # 运行测试
    pytest.main([__file__, "-v", "--tb=short"])