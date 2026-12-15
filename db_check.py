"""
Запуск из папки проекта (где лежат config.py и .env):

    python db_check.py

Пробует подключиться к Postgres разными способами и показывает, какой работает.
Пароль не печатается.
"""
import asyncio

import asyncpg

from config import settings


async def try_connect(label: str, host: str, **kwargs) -> bool:
    results = []
    for attempt in range(3):                      # 3 раза: ловим «плавающие» обрывы
        try:
            conn = await asyncpg.connect(
                host=host,
                port=settings.db_port,
                user=settings.db_user,
                password=settings.db_password,
                database=settings.db_name,
                timeout=10,
                **kwargs,
            )
            await conn.fetchval("select 1")
            await conn.close()
            results.append("ok")
        except Exception as e:
            results.append(f"{type(e).__name__}: {e}")
    good = results.count("ok")
    status = "OK  " if good == 3 else ("ЧАСТИЧНО" if good else "FAIL")
    print(f"{status:9} {label}  ({good}/3 удачных)")
    if good < 3:
        print(f"          последняя ошибка: {[r for r in results if r != 'ok'][-1]}")
    return good == 3


async def main():
    host = settings.db_host
    print(f"Проверяю {host}:{settings.db_port}, база {settings.db_name}, пользователь {settings.db_user}\n")

    variants = [
        (f"{host}, ssl по умолчанию (prefer)", host, {}),
        (f"{host}, ssl=False", host, {"ssl": False}),
        (f"{host}, ssl=require", host, {"ssl": "require"}),
    ]
    if host == "localhost":                       # на Windows localhost иногда уходит в IPv6 (::1)
        variants += [
            ("127.0.0.1, ssl по умолчанию", "127.0.0.1", {}),
            ("127.0.0.1, ssl=False", "127.0.0.1", {"ssl": False}),
        ]

    working = []
    for label, h, kw in variants:
        if await try_connect(label, h, **kw):
            working.append((label, h, kw))

    print()
    if not working:
        print("Ни один способ не сработал: проблема не в настройках SSL/адреса.")
        print("Проверьте, что Postgres запущен и слушает этот порт, и нет ли VPN/антивируса/файрвола.")
        return

    label, h, kw = working[0]
    print(f"Рабочий вариант: {label}")
    if h != host:
        print(f"  -> в .env поставьте DB_HOST={h}")
    if "ssl" in kw:
        print(f'  -> в db.py в connect_args добавьте: "ssl": {kw["ssl"]!r}')
    if h == host and not kw:
        print("  -> настройки подключения в порядке, дело в чём-то другом (смотрите, кто ещё занимает соединения)")


asyncio.run(main())