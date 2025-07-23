from paper_processor import PaperProcessor
import asyncio

processor = PaperProcessor("deepseek",api_key="sk-1234567890")
print(asyncio.run(processor.chat_response("python怎么使用")))
