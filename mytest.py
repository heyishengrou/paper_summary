from paper_processor import PaperProcessor
import asyncio
import os
from dotenv import load_dotenv

load_dotenv()
file_path = "/Users/panwen/Desktop/PaperSummary/papers/HarmonizingMacroFinancialFactorsandTwitterSentimentAnalysisinForecastingStockMarketTrends.html"
copy_file_path = "/Users/panwen/Desktop/PaperSummary/papers/2406.10811v1copy.pdf"

deepseek_api_key = os.getenv("DEEPSEEK_API_KEY")
print(f"DeepSeek API Key: {deepseek_api_key}")
processor = PaperProcessor("deepseek","sk-1d84ecfa4cd646f2910b7b19eab80d2c")



