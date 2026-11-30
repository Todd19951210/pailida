"""測試能不能連上 Gemini。執行：.venv/Scripts/python test.py"""
import os

from dotenv import load_dotenv
from google import genai

load_dotenv()  # 從 .env 讀取金鑰
api_key = os.getenv("GEMINI_API_KEY")

if not api_key or "請把這裡" in api_key:
    raise SystemExit("找不到金鑰：請打開 .env，把 GEMINI_API_KEY= 後面換成你的金鑰並存檔。")

client = genai.Client(api_key=api_key)
response = client.models.generate_content(
    model="gemini-3.5-flash",
    contents="用一句繁體中文（台灣用語）跟我打招呼，說你已經準備好幫小賣家寫文案了。",
)
print("✅ 連線成功！Gemini 回覆：")
print(response.text)
