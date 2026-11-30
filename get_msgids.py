import asyncio
from pyrogram import Client
from pyrogram.raw import functions, types
from config import API_ID, API_HASH, SESSION, GIFT_ID

async def main():
    async with Client(SESSION, api_id=API_ID, api_hash=API_HASH) as app:
        msg_ids = []
        offset = ''
        while True:
            saved = await app.invoke(functions.payments.GetSavedStarGifts(peer=types.InputPeerSelf(), offset=offset, limit=100))
            for g in saved.gifts:
                if g.can_upgrade and g.gift.id == GIFT_ID:
                    msg_ids.append(g.msg_id)
            if not saved.next_offset:
                break
            offset = saved.next_offset
        print('MSG_IDS =', msg_ids)

asyncio.run(main())
