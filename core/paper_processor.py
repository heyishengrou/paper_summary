#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
论文处理器类 - 将整个项目抽象为一个类
包含论文文件处理、AI总结、目录生成等功能
"""

import asyncio
import os
import json
import ast
import time
from pathlib import Path
from typing import List, Dict, Optional, Union
from playwright.async_api import async_playwright
from openai import OpenAI
import re
from dotenv import load_dotenv

class PaperProcessor:
    """
    论文处理器类
    
    主要功能:
    1. 管理登录状态
    2. 批量处理论文文件
    3. 使用AI生成论文总结
    4. 生成论文目录信息
    5. 保存处理结果
    """
    

    def __init__(self, 
                 model: str,
                 api_key: str ,
                 ):
        """
        初始化论文处理器
        
        Args:
            model: 模型名称deepseek或者gemini
            api_key: DeepSeek API密钥
        """
        self.model = model
        if model == "deepseek":
            self.page_url = "https://chat.deepseek.com/"
            self.api_base_url = "https://api.deepseek.com"
        elif model == "gemini":
            self.page_url = "https://gemini.google.com/app"
            self.api_base_url = None  # Gemini不使用OpenAI兼容的API
        self.api_key = api_key
        
        # 设置工作目录和相关路径
        script_dir = os.path.dirname(os.path.abspath(__file__))
        # 应该统一使用Path对象
        self.project_root_dir = Path(os.path.dirname(script_dir))
        self.papers_folder = self.project_root_dir / "data" / "papers"
        self.summary_folder = self.project_root_dir / "data" / "summary"
        self.state_file = self.project_root_dir / "data" / f"{self.model}_login_state.json"
        
        
        # 创建必要的文件夹
        self.papers_folder.mkdir(exist_ok=True)
        self.summary_folder.mkdir(exist_ok=True)
        
        # 初始化OpenAI客户端（仅对deepseek）
        if model == "deepseek":
            self.client = OpenAI(api_key=self.api_key, base_url=self.api_base_url)
        else:
            self.client = None
        
        # 目录生成模板
        self.catalog_templates = {
            "default": """你需要根据内容生成一个list，list第一个元素是论文的题目，第二个元素是一个数组，
                        里面是这篇论文的关键词，第三个元素是论文的文件名，注意论文的文件名和论文的题目很大可能不一样
                        下面是一个生成的例子：
                        ["estimation of hidden liquidity",["hidden liquidity","estimation of hidden liquidity"],"archiv171.pdf"]""",
            
            "detailed": """请根据论文内容生成一个详细的目录信息列表，格式为：
                        [论文标题, [关键词1, 关键词2, ...], 文件名]
                        要求：1) 提取准确的论文标题；2) 识别5-8个核心关键词；3) 保留原始文件名""",
        }
    def preprocess_filenames_in_folder(self, folder_path: str) -> bool:
        folder = Path(folder_path)

        if not folder.is_dir():
            return False

        space_pattern = re.compile(r'\s+|　')
        special_char_pattern = re.compile(r'[/\-*_:*?"<>|&\'!@#$%^()\[\]{}.,，。、；：？！“‘”’—…—\u2013\u2014\u2026\uFF0C\uFF1A\u3001]')
        multiple_underscore_pattern = re.compile(r'_{2,}')

        items_to_rename = []
        for item in folder.iterdir():
            old_name = item.name
            new_name = old_name

            new_name = space_pattern.sub('_', new_name)
            new_name = special_char_pattern.sub('', new_name)
            new_name = multiple_underscore_pattern.sub('_', new_name)
            new_name = new_name.strip('_')

            if not new_name:
                continue # 跳过空名文件，但不视为失败

            if item.is_file():
                name_part, ext_part = os.path.splitext(new_name)
                if not ext_part:
                    original_name_part, original_ext_part = os.path.splitext(old_name)
                    if original_ext_part:
                        new_name = f"{name_part[:len(name_part)-len(original_ext_part)+1]}{original_ext_part}"

            if new_name != old_name:
                items_to_rename.append((item, folder / new_name))

        for old_item_path, new_item_path in items_to_rename:
            try:
                old_item_path.rename(new_item_path)
            except OSError:
                return False # 任何重命名错误都导致失败

        return True # 所有操作成功，返回 True
    
    # ==================== 文件管理方法 ====================
    
    def get_paper_files(self) -> List[Path]:
        """
        获取论文文件夹中的所有文件
        
        Returns:
            List[Path]: 文件路径列表
        """
        if not self.papers_folder.exists():
            print(f"错误: 论文文件夹 '{self.papers_folder}' 不存在")
            return []
        
        files = [f for f in self.papers_folder.iterdir() if f.is_file()]
        print(f"找到 {len(files)} 个论文文件")
        return files
    
    def get_summary_files(self) -> List[Path]:
        """
        获取总结文件夹中的所有Markdown文件
        
        Returns:
            List[Path]: Markdown文件路径列表
        """
        if not self.summary_folder.exists():
            print(f"错误: 总结文件夹 '{self.summary_folder}' 不存在")
            return []
        
        md_files = [f for f in self.summary_folder.iterdir() 
                   if f.is_file() and f.suffix == '.md']
        print(f"找到 {len(md_files)} 个总结文件")
        return md_files
    
    def read_file_content(self, file_path: Union[str, Path]) -> Optional[str]:
        """
        读取文件内容
        
        Args:
            file_path: 文件路径
            
        Returns:
            str: 文件内容，读取失败返回None
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            print(f"读取文件 {file_path} 时发生错误: {e}")
            return None
    
    # ==================== 登录状态管理 ====================
    
    async def save_login_state(self) -> bool:
        
        """
        保存登录状态
        
        Returns:
            bool: 保存是否成功
        """
        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=False)
                context = await browser.new_context()
                page = await context.new_page()

                await page.goto(self.page_url)
                
                print(f"\n=== 请在打开的浏览器中完成{self.model}登录 ===")
                print("=== 登录成功后，请在终端按 Enter 键继续... ===")
                
                input()  # 等待用户手动登录
                
                await context.storage_state(path=str(self.project_root_dir/"data"/ f"{self.model}_login_state.json"))
                await browser.close()
                
                print(f"--- 登录状态已保存到 '{self.state_file}' ---")
                return True
                
        except Exception as e:
            print(f"保存登录状态时发生错误: {e}")
            return False
    
    def check_login_state(self) -> bool:
        """
        检查登录状态文件是否存在
        
        Returns:
            bool: 登录状态文件是否存在
        """
        return self.state_file.exists()
    
    # ==================== AI处理方法 ====================
    
    def check_markdown_format(self, text: str) -> str:
        """
        检查并修正Markdown格式
        
        Args:
            text: 待检查的文本
            
        Returns:
            str: 格式化后的文本
        """
        if not self.client:
            print("当前模型不支持OpenAI客户端，跳过Markdown格式检查")
            return text
            
        try:
            response = self.client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {"role": "system", "content": "请检查文字是否符合markdown格式，如果不符合，请将文字转化为markdown格式，如果符合，则输出null"},
                    {"role": "user", "content": text},
                ],
                stream=False
            )
            
            result = response.choices[0].message.content
            if result == "null":
                print("文字符合markdown格式")
                return text
            else:
                print("文字不符合markdown格式，已修正")
                return result
                
        except Exception as e:
            print(f"检查Markdown格式时发生错误: {e}")
            return text
    ## valuable
    async def chat_response(self, 
                            prompt: str,
                            file_path: Path = None,
                            deepthink: bool = False,
                            internet_search: bool = False,                           
                            ):
        """
        使用DeepSeek回答问题
        
        Args:
            file_path: 论文文件路径
            prompt: 总结提示词         
        Returns:
            str: 总结内容，失败返回None
        """
        send_button = ""
        end_button = ""
        summary_selector = ""
        if self.model == "deepseek":
            send_button = 'div[role="button"][aria-disabled="false"]'
            end_button = 'div[role="button"][aria-disabled="true"]'
            summary_selector = 'div.ds-markdown--block'

        elif self.model == "gemini":
            send_button = 'button.send-button'
            end_button = 'button[data-node-type="speech_dictation_mic_button"]'
            summary_selector = 'div.markdown.markdown-main-panel'

        if not self.check_login_state():
            print("错误: 未找到登录状态文件，请先执行登录")
            return None
        
        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=False, slow_mo=500)
                page = await browser.new_page(storage_state=str(self.state_file))
                
                await page.goto(self.page_url)
                if deepthink:
                    await page.get_by_role("button", name="深度思考 (R1)").click()
                if internet_search:
                    await page.get_by_role("button", name="联网搜索").click()

                if file_path is not None:               
                    # 上传文件
                    file_chooser = page.locator('input[type="file"]')
                    await file_chooser.set_input_files(str(file_path))
                
                # 输入提示词
                input_box = 'textarea'
                await page.wait_for_selector(input_box)
                await page.fill(input_box, prompt)
                
                # 发送
                await page.wait_for_selector(send_button)
                await page.click(send_button)
                
                # 等待响应完成
                time.sleep(1)
                await page.wait_for_selector(end_button, timeout=600000)  # 10分钟超时
                
                # 获取总结结果                
                summary_elements = await page.query_selector_all(summary_selector)                
                if summary_elements:
                    latest_summary = summary_elements[-1]
                    summary_text = await latest_summary.inner_text()
                    await browser.close()
                    return summary_text
                else:
                    await browser.close()
                    return None
                    
        except Exception as e:
            print(f"总结论文时发生错误: {e}")
            return None
    
    def generate_catalog_info(self, file_path: Union[str, Path], template: str = "default") -> Optional[List]:
        """
        生成论文目录信息
        
        Args:
            file_path: Markdown文件路径
            template: 使用的模板类型
            
        Returns:
            List: [标题, [关键词], 文件名] 格式的列表
        """
        content = self.read_file_content(file_path)
        if not content:
            return None
        
        if not self.client:
            print("当前模型不支持OpenAI客户端，跳过目录信息生成")
            return None
            
        try:
            response = self.client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {"role": "system", "content": self.catalog_templates.get(template, self.catalog_templates["default"])},
                    {"role": "user", "content": f"file_name:{file_path}\n{content}"},
                ],
                stream=False
            )
            
            catalog_string = response.choices[0].message.content
            catalog = ast.literal_eval(catalog_string.replace("-", ""))
            return catalog
            
        except Exception as e:
            print(f"生成目录信息时发生错误: {e}")
            return None
    
    # ==================== 批量处理方法 ====================
    
    async def process_all_papers(self, 
                                custom_prompt: Optional[str] = None,
                                deepthink: bool = False) -> Dict[str, str]:
        """
        批量处理所有论文文件
        
        Args:
            custom_prompt: 自定义提示词
            deepthink: 是否启用深度思考
            
        Returns:
            Dict[str, str]: {文件名: 总结内容} 的字典
        """
        paper_files = self.get_paper_files()
        results = {}
        
        for file_path in paper_files:
            print(f"\n正在处理: {file_path.name}")
            
            prompt = custom_prompt or f'请详细总结这份关于{file_path.name}的PDF文档，包括标题以及论文的关键信息，注意如果文章题目是英文则保留英文，如果中文则是中文，将文章中所用到的股票因子作为关键词，放在第一部分，之后提取关键信息、主要论点和任何重要的图表数据，并且需要保留重要的公式。请用清晰，简洁的结构化格式输出。整个文档要以markdown代码的形式生成'
            
            summary = await self.chat_response(prompt,file_path)
            
            if summary:
                # 检查并修正Markdown格式
                formatted_summary = self.check_markdown_format(summary)
                
                # 保存总结文件
                summary_file = self.summary_folder / f"{file_path.name}.md"
                try:
                    with open(summary_file, 'w', encoding='utf-8') as f:
                        f.write(formatted_summary)
                    
                    print(f"总结已保存到: {summary_file}")
                    results[file_path.name] = formatted_summary
                    
                except Exception as e:
                    print(f"保存总结文件时发生错误: {e}")
            else:
                print(f"处理 {file_path.name} 失败")
        
        return results
    
    def generate_all_catalogs(self, template: str = "default"):
        """
        为所有总结文件生成目录信息
        
        Args:
            template: 使用的模板类型
            
        Returns:
            List[Dict]: 包含所有论文信息的字典列表
        """
        summary_files = self.get_summary_files()
        
        for file_path in summary_files:
            print(f"正在生成目录: {file_path.name}")
            
            catalog_info = self.generate_catalog_info(file_path, template)
            
            if catalog_info and len(catalog_info) == 3:
                ######################
                self.check_redundant(self.project_root_dir/"data"/"papers_info.json",catalog_info)
            else:
                print(f"生成 {file_path.name} 的目录信息失败")
                print(catalog_info)
        
        return None
    
    def save_catalog_json(self, catalog_data: List[Dict], filename: str = "papers_info.json") -> bool:
        """
        保存目录信息为JSON文件
        
        Args:
            catalog_data: 目录数据
            filename: 输出文件名
            
        Returns:
            bool: 保存是否成功
        """
        try:
            output_path = self.summary_folder / filename
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(catalog_data, f, indent=2, ensure_ascii=False)
            
            print(f"目录信息已保存到: {output_path}")
            return True
            
        except Exception as e:
            print(f"保存目录JSON时发生错误: {e}")
            return False
    
    # ==================== 主要工作流程 ====================
    
    async def workflow(self, 
                                   custom_prompt: Optional[str] = None,
                                   deepthink: bool = False,
                                   catalog_template: str = "default") -> bool:
        """
        运行完整的工作流程
        
        Args:
            custom_prompt: 自定义总结提示词
            deepthink: 是否启用深度思考
            catalog_template: 目录生成模板
            
        Returns:
            bool: 工作流程是否成功完成
        """
        self.preprocess_filenames_in_folder(self.papers_folder)
        
        print("=" * 60)
        print("开始论文处理工作流程")
        print("=" * 60)
        
        # 1. 检查登录状态
        if not self.check_login_state():
            print("需要先登录，正在启动登录流程...")
            if not await self.save_login_state():
                print("登录失败，无法继续")
                return False
        
        # 2. 批量处理论文
        print("\n开始批量处理论文...")
        summary_results = await self.process_all_papers(custom_prompt, deepthink)
        
        if not summary_results:
            print("没有成功处理任何论文")
            return False
        
        print(f"成功处理了 {len(summary_results)} 篇论文")
        
        # 3. 生成目录信息
        print("\n开始生成目录信息...")
        self.generate_all_catalogs(catalog_template)
        
        
        print("\n=" * 60)
        print("论文处理工作流程完成!")
        print("=" * 60)
        return True
    
    async def add_article(self, article_path: Union[str, Path],prompt: str = "请详细总结这份关于{article_path.name}的PDF文档，包括标题以及论文的关键信息，注意如果文章题目是英文则保留英文，如果中文则是中文，将文章中所用到的股票因子作为关键词，放在第一部分，之后提取关键信息、主要论点和任何重要的图表数据，并且需要保留重要的公式。请用清晰，简洁的结构化格式输出。整个文档要以markdown代码的形式生成"):
        if not self.check_login_state():
            print("错误: 未找到登录状态文件，请先执行登录")
            return None
        print("检查登陆状态成功")
        summary = await self.chat_response(prompt,article_path)
        formatted_summary = self.check_markdown_format(summary)
                
        # 保存总结文件
        article_path = Path(article_path)
        summary_file = self.summary_folder / f"{article_path.name}.md"
        try:
            with open(summary_file, 'w', encoding='utf-8') as f:
                f.write(formatted_summary)
            
            print(f"总结已保存到: {summary_file}")
        except Exception as e:
            print(f"保存总结文件时发生错误: {e}")
        info = self.generate_catalog_info(summary_file)
        json_file_path = self.project_root_dir/"data"/"papers_info.json"
        self.check_redundant(json_file_path,info)


    def check_redundant(self,json_file_path: Union[str, Path],info: List[Dict]):
        new_entry = {
            "Title": info[0],
            "Keyword": info[1],
            "filename": info[2]
        }
        try:
            if json_file_path.exists():
                with open(json_file_path, 'r', encoding='utf-8') as f:
                    existing_data = json.load(f)
            else:
                existing_data = []
        except Exception as e:
            print(f"读取JSON文件时发生错误: {e}")
            existing_data = []

        existing_index = None
        for i, entry in enumerate(existing_data):
            if entry.get("Title") == new_entry["Title"]:
                existing_index = i
                break

        if existing_index is not None:
            # 更新现有条目
            existing_data[existing_index] = new_entry
            print(f"发现重复文件 {new_entry['filename']} 的目录信息")
            # if os.path.exists(self.summary_folder / f"{new_entry['filename']}.md"):
            #     os.remove(self.summary_folder / f"{new_entry['filename']}.md")
            #     print("已删除重复总结文件")
            # if os.path.exists(self.papers_folder / new_entry['filename']):
            #     os.remove(self.papers_folder / new_entry['filename'])
            #     print(f"已删除文件 {new_entry['filename']}")
            return None

        else:
            # 添加新条目
            existing_data.append(new_entry)
            print(f"已添加文件 {new_entry['filename']} 的目录信息")
        # 保存更新后的JSON文件
        try:
            with open(json_file_path, 'w', encoding='utf-8') as f:
                json.dump(existing_data, f, indent=2, ensure_ascii=False)
            print(f"目录信息已保存到: {json_file_path}")
            return new_entry
        except Exception as e:
            print(f"保存JSON文件时发生错误: {e}")
            return None
        






# ==================== 使用示例 ====================

if __name__ == "__main__":
    load_dotenv()
    deepseek_api_key = os.getenv("DEEPSEEK_API_KEY")
    # 创建论文处理器实例
    processor = PaperProcessor("deepseek",deepseek_api_key)
    asyncio.run(processor.workflow())
