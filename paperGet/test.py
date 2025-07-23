import asyncio
import os
import json
from playwright.async_api import async_playwright

async def save_login_state(url) -> bool:
    try:
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=False)
            context = await browser.new_context()
            page = await context.new_page()
            await page.goto(url)
            print(f"\n=== 请在打开的浏览器中完成登录 ===")
            print("=== 登录成功后，请在终端按 Enter 键继续... ===")
            input()  # 等待用户手动登录
            await context.storage_state(path="ssrn_login_state.json")
            await browser.close()
            print(f"--- 登录状态已保存到ssrn_login_state.json ---")
            return True
    except Exception as e:
        print(f"保存登录状态时发生错误: {e}")
        return False

async def open_page(url, name):
    browser = None
    try:
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=False, slow_mo=500)
            context = await browser.new_context(
                storage_state="ssrn_login_state.json",
                accept_downloads=True
            )
            page = await context.new_page()
            await page.goto(url, timeout=1000000)
            await page.wait_for_selector('.button-link.primary')

            # 监听下载事件并点击下载按钮
            async with page.expect_download() as download_info:
                await page.click('.button-link.primary')
            download = await download_info.value

            # 保存为自定义文件名
            save_path = f"downloads/{name}.pdf"
            await download.save_as(save_path)
            print(f"download {name} success, saved as {save_path}")

            await asyncio.sleep(5)  # 等待下载完成
    except Exception as e:
        print(f"总结论文时发生错误: {e}")
    finally:
        if browser:
            await browser.close()

async def main():
    with open("data.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    for name, link in data.items():
        pdf_path = f"downloads/{name}.pdf"
        if os.path.exists(pdf_path):
            print(f"{pdf_path} 已存在，跳过。")
            continue
        await open_page(link, name)
        await asyncio.sleep(10)  # 每次下载间隔10秒，防止被封

if __name__ == "__main__":
    asyncio.run(main())
            
