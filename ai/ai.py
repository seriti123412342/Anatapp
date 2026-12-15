from dotenv import load_dotenv
load_dotenv()
import json
from openai import AsyncOpenAI
import os
api_key = os.getenv("AI_API_KEY")

client = AsyncOpenAI(
    base_url="https://api.target-app.shop/v1",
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
        model="gemini-4-carbon",
        messages=[
            {"role": "user", "content": question}
        ],
   
    )

    content = response.choices[0].message.content

    if not content:
        raise ValueError("AI вернул пустой ответ")

    return json.loads(content)
