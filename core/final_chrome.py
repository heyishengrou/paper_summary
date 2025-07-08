import asyncio
from playwright.async_api import async_playwright
import time
import os
from openai import OpenAI

## 获取文件夹的所有论文路径
def get_files_in_folder_simple(folder_path):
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



def check_markdown(summary_text):
    client = OpenAI(api_key="sk-1d84ecfa4cd646f2910b7b19eab80d2c", base_url="https://api.deepseek.com")
    response = client.chat.completions.create(
    model="deepseek-chat",
    messages=[
        {"role": "system", "content": "请检查文字是否符合markdown格式，如果不符合，请将文字转化为markdown格式，如果符合，则输出null"},
        {"role": "user", "content": summary_text},
    ],
    stream=False
    )

    if response.choices[0].message.content == "null":
        print("文字符合markdown格式")
        return summary_text
    else:
        print("文字不符合markdown格式，正在修改为markdown格式")
        return response.choices[0].message.content
    
async def deepseek_summary(file_path, prompt, deepthink=False,internet_search=False):
    async with async_playwright() as p:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        project_root_dir = os.path.dirname(script_dir)
        STATE_FILE = os.path.join(project_root_dir, "data", "deepseek_login_state.json")

        browser = await p.chromium.launch(headless=False, slow_mo=500)
        page = await browser.new_page(storage_state=STATE_FILE)
        try:
            await page.goto("https://chat.deepseek.com/")
            deepthink_button = 'div[role="button"][class="ds-button ds-button--primary ds-button--filled ds-button--rect ds-button--m_3172d9f"]'
            if deepthink:
                await page.click(deepthink_button)
            internet_search_button = 'div[role="button"][class=""ds-button ds-button-primary ds-button-filled ds-button-rect ds-button-m_3172d9f"]'
            file_chooser_locator = page.locator('input[type="file"]')
            await file_chooser_locator.set_input_files(file_path)
            input_box_selector = 'textarea' 
            await page.wait_for_selector(input_box_selector) 
            await page.fill(input_box_selector, prompt)
            send_button_selector = 'div[role="button"][aria-disabled="false"]' 
            await page.wait_for_selector(send_button_selector) # 确保发送按钮加载完成
            await page.click(send_button_selector)
            summary_selector = 'div.ds-markdown--block'
                
            time.sleep(1)
            end_button_selector = 'div[role="button"][aria-disabled="true"]'
            await page.wait_for_selector(end_button_selector,timeout=10*60*1000)##10分钟
        
            # --- 5. 获取最新生成的总结文本 ---
            summary_elements = await page.query_selector_all(summary_selector)
            if summary_elements:
                latest_summary_element = summary_elements[-1]
                summary_text = await latest_summary_element.inner_text()
                return summary_text
            else:
                return None
        except Exception as e:
            print(f"发生错误: {e}")
            return None
    
if __name__ == "__main__":
    # 获取脚本所在目录
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root_dir = os.path.dirname(script_dir)
    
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


