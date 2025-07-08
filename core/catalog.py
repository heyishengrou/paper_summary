#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from openai import OpenAI
import os
import json
import ast
import sys

# API配置
API_Key = "sk-1d84ecfa4cd646f2910b7b19eab80d2c"

# 预定义的目录生成提示词模板
CATALOG_TEMPLATES = {
    "default": """你需要根据内容生成一个list，list第一个元素是论文的题目，第二个元素是一个数组，
                里面是这篇论文的关键词，第三个元素是论文的文件名，注意论文的文件名和论文的题目很大可能不一样
                下面是一个生成的例子：
                ["estimation of hidden liquidity",["hidden liquidity","estimation of hidden liquidity"],"archiv171.pdf"]""",
    
    "detailed": """请根据论文内容生成一个详细的目录信息列表，格式为：
                [论文标题, [关键词1, 关键词2, ...], 文件名]
                要求：1) 提取准确的论文标题；2) 识别5-8个核心关键词；3) 保留原始文件名
                示例：["深度学习在股票预测中的应用",["深度学习","股票预测","神经网络","时间序列","机器学习"],"dl_stock_prediction.pdf"]""",
    
    "academic": """分析学术论文并生成目录信息，返回格式：[标题, [学术关键词], 文件名]
                关键词应包括：研究领域、方法论、核心概念、应用场景
                示例：["Transformer架构在自然语言处理中的突破",["Transformer","注意力机制","自然语言处理","深度学习","序列建模"],"transformer_nlp.pdf"]"""
}

def read_md_file_as_string(file_path):
    """
    读取一个 Markdown (.md) 文件并将其内容作为字符串返回。

    Args:
        file_path (str): Markdown 文件的完整路径。

    Returns:
        str: 文件的全部内容字符串。如果文件不存在或读取失败，则返回 None。
    """
    try:
        # 使用 'with open(...) as f:' 这是一个推荐的做法
        # 它可以确保文件在操作结束后自动关闭，即使发生错误。
        # 'r' 表示以读取模式打开
        # 'utf-8' 是处理中文和其他字符集的推荐编码
        with open(file_path, 'r', encoding='utf-8') as f:
            # 使用 .read() 方法读取文件的所有内容
            file_content = f.read()
            return file_content
    except FileNotFoundError:
        print(f"错误: 找不到文件 '{file_path}'。请检查路径。")
        return None
    except Exception as e:
        print(f"读取文件时发生错误: {e}")
        return None

def get_files_in_folder_simple(folder_path):
    """
    获取文件夹中所有文件的路径列表
    
    Args:
        folder_path (str): 文件夹路径
        
    Returns:
        list: 文件路径列表
    """
    file_paths = []
    # 检查路径是否存在且是一个文件夹
    if not os.path.isdir(folder_path):
        print(f"错误: 路径 '{folder_path}' 不是一个有效的文件夹。")
        return []
    # 使用 os.listdir() 获取文件夹中的所有项目（文件和文件夹）
    for item_name in os.listdir(folder_path):
        # 拼接项目的完整路径
        full_path = os.path.join(folder_path, item_name)
        # 检查项目是否是文件
        if os.path.isfile(full_path):
            file_paths.append(full_path)          
    return file_paths

def get_catalog(file):
    """
    使用DeepSeek API分析文件内容，生成论文目录信息
    
    Args:
        file (str): 文件路径
        
    Returns:
        str: API返回的目录信息字符串
    """
    summary_text = read_md_file_as_string(file)
    
    client = OpenAI(api_key=API_Key, base_url="https://api.deepseek.com")

    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": CATALOG_TEMPLATES["default"]},
            {"role": "user", "content": "file_name:"+file+"\n"+summary_text},
        ],
        stream=False
    )
    return response.choices[0].message.content

def transform_data_to_dicts(raw_data_list):
    """
    将原始数据列表转换为字典列表
    
    Args:
        raw_data_list (list): 原始数据列表
        
    Returns:
        list: 转换后的字典列表
    """
    transformed_data = []
    
    # 遍历原始数据列表中的每一个子列表
    for item in raw_data_list:
        # 确保每个子列表有3个元素
        if len(item) == 3:
            # 创建一个新的字典，将列表元素映射到字典的键
            paper_info_dict = {
                "Title": item[0],       # 列表的第一个元素
                "Keyword": item[1],     # 列表的第二个元素
                "filename": item[2]     # 列表的第三个元素
            }
            # 将新创建的字典添加到结果列表中
            transformed_data.append(paper_info_dict)
        else:
            print(f"警告: 发现格式不正确的条目，已跳过: {item}")
            
    return transformed_data

def create_and_save_json(data_array, file_name):
    """
    将一个包含论文信息的字典列表保存为 JSON 文件。
    
    Args:
        data_array (list): 要保存的数据
        file_name (str): 输出文件名
    """
    try:
        with open(file_name, 'w', encoding='utf-8') as f:
            json.dump(data_array, f, indent=2, ensure_ascii=False)
        
        print(f"--- 成功创建并保存 JSON 文件: '{file_name}' ---")
    
    except Exception as e:
        print(f"保存 JSON 文件时发生错误: {e}")

def main():
    """
    主函数：处理所有文件并生成目录
    """
    # 获取脚本所在目录
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root_dir = os.path.dirname(script_dir)
    
    # 设置文件夹路径（相对于脚本位置）
    my_folder = os.path.join(project_root_dir, "data", "summary")
    raw_papers_data = []
    
    # 获取文件夹中的所有文件
    file_list = get_files_in_folder_simple(my_folder)
    
    # 处理每个文件
    for file in file_list:
        catalog_string = get_catalog(file)
        try:
            # 将字符串转换为实际的列表
            catalog = ast.literal_eval(catalog_string.replace("-", ""))
            raw_papers_data.append(catalog)
        except (ValueError, SyntaxError) as e:
            print(f"解析失败: {catalog_string}")
            print(f"错误: {e}")
            continue

    # 在循环外部进行转换和保存
    transformed_papers_data = transform_data_to_dicts(raw_papers_data)

    # 定义要创建的 JSON 文件名（相对于脚本位置）
    output_json_file = os.path.join(project_root_dir, "data", "papers_info.json")

    # 调用保存函数来创建和保存文件
    create_and_save_json(transformed_papers_data, output_json_file)

if __name__ == "__main__":
    main() 