import openai
DEEPSEEK_API_KEY="sk-9b00d2c4fa1747fdbd1796719b0aa710"

client = openai.OpenAI(api_key=DEEPSEEK_API_KEY, base_url="https://api.deepseek.com")

response = client.chat.completions.create(
    model="deepseek-reasoner",
    messages=[{"role": "user", "content": "What is the capital of France?"}],
)


print(response.choices[0].message.content)