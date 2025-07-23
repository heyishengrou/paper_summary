import re
import json

# 读取html内容
with open('temp/page1.txt', 'r', encoding='utf-8') as f:
    html = f.read()

# 匹配所有<div class="tbody">...内容
tbody_blocks = re.findall(r'<div class="tbody">([\s\S]*?)(?=<div class="tbody">|$)', html)

result = {}
for block in tbody_blocks:
    # 匹配h3标签内的全部内容（包括嵌套标签）
    h3s = re.findall(r'<h3>([\s\S]*?)</h3>', block)
    for h3_html in h3s:
        # 提取a标签的href
        link_match = re.search(r'<a [^>]*href=["\']([^"\']+)["\']', h3_html)
        link = link_match.group(1) if link_match else ''
        # 去除所有HTML标签，获得纯文本
        text = re.sub(r'<[^>]+>', '', h3_html).strip()
        result[text] = link

with open("data.json", "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=4)