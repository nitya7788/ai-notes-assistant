from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client()

names = [m.name for m in client.models.list()]
print("Text models:", [n for n in names if "flash" in n or "gemini-3" in n])
print("Embedding models:", [n for n in names if "embed" in n])

r = client.models.generate_content(model="gemini-3.5-flash-lite", contents="Say hello in 5 words")
print(r.text)