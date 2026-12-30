from dotenv import load_dotenv
load_dotenv()
import json
from openai import AsyncOpenAI
import os
import re

api_key = os.getenv("AI_API_KEY")
base_url = os.getenv("BASE_URL")
client = AsyncOpenAI(
    base_url=base_url,
    api_key=api_key,
    timeout=90.0,
    max_retries=2
)
async def check_models():
    models = await client.models.list()

    for model in models.data:
        print(model.id)

async def ask_ai(question: str):
    response = await client.chat.completions.create(
        model="deepseek-v4.1-flash",
        messages=[
            {"role": "user", "content": question}
        ],
   
    )

    content = response.choices[0].message.content
    print(content)
    if not content:
        raise ValueError("AI вернул пустой ответ")

    content = content.strip()

    content = re.sub(r"^```(?:json)?\s*", "", content)
    content = re.sub(r"\s*```$", "", content)
    return json.loads(content)
