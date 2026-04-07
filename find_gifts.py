import asyncio
from pyrogram import Client
from pyrogram.raw import functions, types

from config import API_ID, API_HASH, SESSION, GIFT_ID


async def main():
    async with Client(SESSION, api_id=API_ID, api_hash=API_HASH) as app:

        # Перебираем все страницы подарков, собираем ViceCream с can_upgrade=True
        msg_ids = []
        offset = ""

        while True:
            saved = await app.invoke(
                functions.payments.GetSavedStarGifts(
                    peer=types.InputPeerSelf(),
                    offset=offset,
                    limit=100,
                )
            )

            for g in saved.gifts:
                if g.gift.id == GIFT_ID and g.can_upgrade:
                    msg_ids.append(g.msg_id)

            if not saved.next_offset:
                break

            offset = saved.next_offset

        print(f"Найдено подарков: {len(msg_ids)}")
        print(f"MSG_IDS = {msg_ids}")


if __name__ == "__main__":
    asyncio.run(main())
