from core.paper_processor import PaperProcessor
import asyncio

paper_processor = PaperProcessor("deepseek","")


print(asyncio.run(paper_processor.chat_response("600MB的json变成pkl大概有多大",deepthink=True,internet_search=True)))