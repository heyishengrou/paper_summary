from paper_processor import PaperProcessor

processor = PaperProcessor("deepseek",api_key="sk-1234567890")

print(processor.read_file_content("/Users/panwen/Desktop/茁宇科技/paper_summary2/data/summary/24061svdfsvvs0811v1.pdf.md"))