import asyncio
from pyrogram import Client
from pyrogram.raw import functions
from pyrogram.errors import RPCError

from config import API_ID, API_HASH, SESSION, COLLECTION_SLUG


async def main():
    async with Client(SESSION, api_id=API_ID, api_hash=API_HASH) as app:

        # Узнаём текущий последний номер через любой существующий подарок
        info = await app.invoke(
            functions.payments.GetUniqueStarGift(slug=f"{COLLECTION_SLUG}-1")
        )
        current = info.gift.availability_issued
        print(f"Старт с #{current}")

        # Слушаем новые апгрейды
        while True:
            try:
                await app.invoke(
                    functions.payments.GetUniqueStarGift(slug=f"{COLLECTION_SLUG}-{current + 1}")
                )
                current += 1
                print(f"#{current}")

            except RPCError:
                # Следующий номер ещё не создан — ждём
                await asyncio.sleep(0.01)


if __name__ == "__main__":
    asyncio.run(main())
