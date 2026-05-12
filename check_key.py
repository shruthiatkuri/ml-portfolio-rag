from dotenv import load_dotenv
import os

load_dotenv(override=True)
k = os.getenv('OPENAI_API_KEY')

if k is None:
    print("❌ NOT FOUND — .env file not being read")
else:
    print(f"Length: {len(k)}")
    print(f"Starts with: {k[:10]}")
    print(f"Has quotes: {chr(34) in k or chr(39) in k}")
    print(f"Has space: {' ' in k}")
    print(f"Has newline: {chr(10) in k}")