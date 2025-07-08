#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
script_dir = os.path.dirname(os.path.abspath(__file__))
project_root_dir = os.path.dirname(script_dir)
STATE_FILE = os.path.join(project_root_dir, "data", "deepseek_login_state.json")

import asyncio

# 从 final_chrome.py 导入函数
from final_chrome import (
    get_files_in_folder_simple ,  # 重命名避免冲突
    check_markdown,
    deepseek_summary
)

# 从 cookie.py 导入函数
from cookie import (
    save_login_state
)

# 从 catalog.py 导入函数
from catalog import main


if __name__ == "__main__":
    if os.path.exists(STATE_FILE):
        print(f"会话状态文件 '{STATE_FILE}' 已存在。如果你想重新登录，请先删除此文件。")
    else:
        asyncio.run(save_login_state())

    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # 设置文件夹路径（相对于脚本位置）
    my_folder = os.path.join(project_root_dir, "data", "papers")

    file_list = get_files_in_folder_simple(my_folder)
    for i in range(len(file_list)):
        file_path = file_list[i]
        prompt = f'请详细总结这份关于{file_path}的PDF文档，提取关键信息，将文章中所用到的股票因子作为关键词，放在第一部分，之后提取关键信息、主要论点和任何重要的图表数据，并且需要保留重要的公式。请用清晰，简洁的结构化格式输出。整个文档要以markdown代码的形式生成'
        result = asyncio.run(deepseek_summary(file_path,prompt))
        result = check_markdown(result)
        with open(f'/{file_path}.md'.replace("papers","summary"),'w',encoding='utf-8') as f:
            f.write(result)
            print(f"--- 总结已成功保存到文件: {f'/{file_path}.md'.replace('papers','summary')} ---") 
    main()

