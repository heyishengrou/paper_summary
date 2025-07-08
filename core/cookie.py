import asyncio
from playwright.async_api import async_playwright
import os

# 获取脚本所在目录并定义保存会话状态的文件路径
script_dir = os.path.dirname(os.path.abspath(__file__))
project_root_dir = os.path.dirname(script_dir)

STATE_FILE = os.path.join(project_root_dir, "data", "deepseek_login_state.json")

async def save_login_state():
    """
    启动一个浏览器，让用户手动登录，然后保存会话状态。
    """
    async with async_playwright() as p:
        # 启动一个可见的浏览器，方便手动操作
        browser = await p.chromium.launch(headless=False)
        # 创建一个上下文
        context = await browser.new_context()
        page = await context.new_page()

        await page.goto("https://chat.deepseek.com/")
        
        print("\n=== 请在打开的浏览器中手动完成登录（扫码或密码）。===")
        print(f"=== 登录成功后，请在此终端按 Enter 键继续... ===")
        
        # 暂停脚本，等待用户手动登录
        input() 
        
        # 将当前 context 的状态（包括 cookies）保存到文件
        await context.storage_state(path=STATE_FILE)
        
        print(f"--- 会话状态已成功保存到 '{STATE_FILE}'。---")
        
        # 关闭浏览器
        await browser.close()

if __name__ == "__main__":
    # 在 Jupyter/Colab 中运行需要先应用这个补丁
    # import nest_asyncio
    # nest_asyncio.apply()
    
    # 检查状态文件是否已经存在，避免重复登录
    if os.path.exists(STATE_FILE):
        print(f"会话状态文件 '{STATE_FILE}' 已存在。如果你想重新登录，请先删除此文件。")
    else:
        asyncio.run(save_login_state())



        