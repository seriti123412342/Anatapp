
from models import EntityData, Guide


def create_entity_prompt(html, data):
    return f"""
    Пользователь хочет отслеживать информацию на сайте.

    Запрос пользователя:
    {data.text}

    HTML страницы:
    {html}

    Твоя задача:
    1. Определи, какие данные хочет отслеживать пользователь.
    2. Создай описание каждого поля.
    3. Найди CSS-селекторы для получения этих данных через Playwright.
    
    Помни важную условность, твой ответ в guide должен именно делать путь с html тегами 
    (путь проходится через playwright, мой код буквально идет по твоему заданному пути и берет данные)
    и чтобы вел он на правильную выщь (например пользователь просит цену,ты пишешь путь к отслежке цены)
    
    и так же сделай так, чтобы селекторы были максимально точными и не захватывали лишние элементы.
    Верни JSON строго в таком формате:

    {{
        "fields": [
            {{
                "key": "price",
                "name": "Цена",
                "description": "Текущая цена товара",
                "data_type": "float",
                "unit": "RUB",
                "required": true
            }}
        ],
        "selectors": [
            {{
                "key": "price",
                "selector": ".product-price",
                "method": "text",
                "transform": "regex:payment-value\">([0-9]+(?:\\.[0-9]+)?)\\s*₽"
                
            }}
        ]
    }}

    Если значение уже извлекается в нужном формате, укажи:
    "transform": null
    """

def is_changed_html_prompt(historylist: list, guidelist: list):
    data = "\n\n".join(
        f"""
        GUIDE ID: {guide.id}
        Запрос пользователя: {guide.text_in_prompt}

        HISTORY:
        {history.fields}
        """
        for guide in guidelist
        for history in historylist
        if history.entity_id == guide.entity_id
    )

    return f"""
    Определи, какие HISTORY логически не соответствуют
    запросам пользователей в соответствующих GUIDE.

    {data}

    Верни ID только тех GUIDE, которые требуют обновления.

    Ответ строго в формате списка:
    [1, 2, 3]

    Если все данные соответствуют:
    []
    """