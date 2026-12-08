from dotenv import load_dotenv
load_dotenv()
import json
from openai import AsyncOpenAI
import os
api_key = os.getenv("AI_API_KEY")

client = AsyncOpenAI(
    base_url="https://api.freepay.space/v1",
    api_key=api_key,
    timeout=90.0,
    max_retries=2
)

async def ask_ai(question: str):
    response = await client.chat.completions.create(
        model="deepseek-v4-pro",
        messages=[
            {"role": "user", "content": question}
        ],
        response_format={"type": "json_object"}
    )

    content = response.choices[0].message.content
    print("AI RESPONSE:", repr(content))
    print(repr(response))
    if not content:
        raise ValueError("AI вернул пустой ответ")
    return json.loads(content)
