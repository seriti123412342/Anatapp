from db.models import *
from app.schemas import *
from db.db import SessionDep
from ai.ai_prompts import *
from ai.ai import ask_ai
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from urllib.parse import urlparse


from urllib.parse import urlparse
from fastapi import HTTPException

from .services import *


async def update_histories_servc(session: SessionDep, page, browser):
    e_d = await session.scalars(
        select(Entity)
        .options(selectinload(Entity.guide))
        .order_by(Entity.id.asc())
    )

    entities = e_d.all()

    #LISTS AND ПЕРЕМЕННЫЕ
    problem_entities = []
    histories = []
    preveious_exists = 0
    result = []
    broken_ip_domains = []
    
# 
    extracted = await extract_all(entities, browser, 5)

    for item, (data, is_broken) in zip(entities, extracted):
        skip_item = False
        
        guide = item.guide

        domain = get_domain(guide.url)
        if domain in broken_ip_domains:
            problem_entities.append(item.id)
            continue

            
        previous = await session.scalar(
        select(EntityData)
        .where(EntityData.entity_id == item.id)
        .order_by(EntityData.created_at.desc())
        .limit(1)
        )

        differences = 0

       
        
        entity_broken = is_broken
        for field in item.fields:
            difference_type = ""
            final = ""
            value = next((x["value"] for x in data if x["key"] == field["key"]), None)
 
            data_type = field["data_type"]
            if data_type == "int" and type(value) is not int:
                entity_broken = True
            elif data_type == "float" and not isinstance(value, (int, float)):
                entity_broken = True
            elif data_type == "string" and not isinstance(value, str):
                entity_broken = True
            

            if entity_broken:
                problem_entities.append(item.id)
                if has_techerror(guide):
                    broken_ip_domains.append(domain)
                    skip_item = True
                    break
                
                
                selectors = guide.selectors

                if isinstance(selectors, dict):
                    selectors = [
                        {"key": key, **value}
                        for key, value in selectors.items()
                        if isinstance(value, dict)
                    ]

               
                selector = next(
                    (s for s in selectors if s.get("key") == field["key"]),
                    None
                )

                print("FIELD:", field["key"])
                print("SELECTOR:", selector)
                print("METHOD:", selector.get("method") if selector else None)
                
                if selector and selector.get("method") == "not_in_stock":
                    result.append({
                        "entity_id": item.id,
                        "entity_title": item.title,
                        "key": field["key"],
                        "url": guide.url,
                        "history_value": None,
                        "differences": None,
                        "final": f"Внимание! Данные для поля «{field['key']}» указывают на отсутствие товара в наличии. Рекомендуем проверить страницу позже."
                    })
                    continue


                print(f"Упс! Данные для парсера {field["key"]} от entity {item.id}изменились, уже исправляем")

                ques = Question(
                    text=guide.text_in_prompt,
                    url=guide.url,
                    title=item.title,
                )

                new_item, need_to_change = await update_entity_from_url(
                    ques=ques,
                    session=session,
                    browser=browser,
                    entity_to_update=item,
                    cangetnull=True
                )
                if need_to_change is False:
                    broken_ip_domains.append(domain)
                    skip_item = True
                    break

                if selector and selector.get("method") == "not_in_stock":
                    result.append({
                        "entity_id": item.id,
                        "entity_title": item.title,
                        "key": field["key"],
                        "url": guide.url,
                        "history_value": None,
                        "differences": None,
                        "final": f"Внимание! Данные для поля «{field['key']}» указывают на отсутствие товара в наличии. Рекомендуем проверить страницу позже."
                    })
                    
                
                guide = new_item.guide
                item = new_item

                data, is_broken = await extract_data(guide, browser)

            if skip_item:
                continue


            key = field["key"]

            new_value = next((x["value"] for x in data if x["key"] == key), None)
            old_value = next((x["value"] for x in previous.fields if x["key"] == key), None)

            history = EntityData(entity_id=item.id, fields=data)
            if old_value == None:
                old_value = new_value
            if previous:
                preveious_exists += 1


                if field["data_type"] in ["float", "int", "integer"]:

                    if new_value == None:
                        continue
                    if data_type == "float":
                        new_value = float(new_value)
                        old_value = float(old_value)
                    else:
                        new_value = int(new_value)
                        old_value = int(old_value)

                    if new_value != old_value:
                        histories.append(history)

                    differences = new_value - old_value
                    if differences > 0:
                        difference_type = "+"
        
                    
                    result.append({
                    "entity_id": item.id,
                    "key": field["key"],
                    "entity_title": item.title,
                    "url": guide.url,
                    "history_value": new_value,
                    "differences": differences,
                    "final": f"Ваши данные изменились на {difference_type}{differences} за последнее обновление"
                    })
            
                elif field["data_type"] in ["string", "str"]:
                    
                    

                    if new_value != old_value:
                        history = EntityData(entity_id=item.id, fields=data)
                        histories.append(history)

                    differences = new_value
                    if old_value == new_value:
                        final = f"Ваши данные {differences} Не изменились за последнее обновление "
                    else:
                        final = f"Ваши данные из:{old_value} стали:{differences} за последнее обновление"

                        
                    result.append({
                    "entity_id": item.id,
                    "history_value": new_value,
                    "entity_title": item.title,
                    "key": field["key"],
                    "differences": differences,
                    "final": final
                    })
                        

            else:
                histories.append(history)
    
    return result, histories, preveious_exists, problem_entities








async def update_one_history_serv(session: SessionDep, entity_id: int, browser):
    print("що")
    histories = []
    no_changed_history = []
    result = []
    differences = None

    entity_result = await session.execute(
        select(Entity)
        .options(selectinload(Entity.guide))
        .where(Entity.id == entity_id)
    )
    
    entity = entity_result.scalar_one_or_none()
    if entity is None:
        raise HTTPException(
        status_code=404,
        detail="Entity не найдена"
    )


    previous = await session.scalar(
        select(EntityData)
        .where(EntityData.entity_id == entity.id)
        .order_by(EntityData.created_at.desc())
        .limit(1)
        )
    guide = entity.guide

    data, is_broken = await extract_data(guide, browser)

    changed = False
    history = EntityData(entity_id=entity.id, fields=data)

    for field in entity.fields:
        operation = ""
        final = ""
        key = field["key"]

        new_value = next(
            (x["value"] for x in data if x["key"] == key),
            None
        )

        if previous:
            old_value = next(
                (x["value"] for x in previous.fields if x["key"] == key),
                None
            )

            if old_value != new_value:
                changed = True

            if new_value is None or old_value is None:
                continue

            if field["data_type"] in ["float", "int", "integer"]:
                if field["data_type"] == "float":
                    new_value = float(new_value)
                    old_value = float(old_value)
                else:
                    new_value = int(new_value)
                    old_value = int(old_value)

                differences = new_value - old_value
                if (new_value - old_value) > 0:
                    operation = "+"
            else:
                differences = new_value



            if new_value == old_value:
                final = "нет изменений"
            else: 
                final = f"изменилось на {operation}{differences}"


            result.append({
                "key": key,
                "history_value": new_value,
                "old_value": old_value,
                "differences": differences,
                "final": final
            })

        else:
            result.append({
                "key": key,
                "history_value": new_value,
                "final": f"Ваша история: {new_value}"
            })

    if changed:
        histories.append(history)
    else:
        no_changed_history.append(history)

    return result, histories, no_changed_history