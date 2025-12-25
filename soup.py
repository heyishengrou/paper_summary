import requests
import playwright
import asyncio # <-- 导入 asyncio
from playwright.async_api import async_playwright

async def get_content():
    async with async_playwright() as p:
        # 注意：如果您在服务器或没有图形界面的环境运行，建议将 headless 设置为 True
        browser = await p.chromium.launch(headless=True) 
        page = await browser.new_page()
        print(f"🚀 正在访问: http://111.35.64.52:30188/userpanel/studentclass")
        await page.goto("http://111.35.64.52:30188/userpanel/studentclass")
        # 增加一个等待，确保页面内容完全加载
        await page.wait_for_timeout(3000) 
        print("--- 渲染后的页面内容 ---")
        print(await page.content())
        print("------------------------")
        await browser.close()

asyncio.run(get_content())