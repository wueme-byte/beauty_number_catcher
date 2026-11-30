import asyncio
from collections import Counter
from pyrogram import Client
from pyrogram.raw import functions, types

from config import API_ID, API_HASH, SESSION


async def main():
    async with Client(SESSION, api_id=API_ID, api_hash=API_HASH) as app:

        msg_ids = []
        offset = ""
        counts = Counter()
        titles = {}

        while True:
            saved = await app.invoke(
                functions.payments.GetSavedStarGifts(
                    peer=types.InputPeerSelf(),
                    offset=offset,
                    limit=100,
                )
            )

            for g in saved.gifts:
                if g.can_upgrade:
                    msg_ids.append(g.msg_id)
                counts[g.gift.id] += 1
                titles[g.gift.id] = getattr(g.gift, "title", None)

            if not saved.next_offset:
                break

            offset = saved.next_offset

        print("--- summary ---")
        for gid, cnt in counts.most_common():
            print(f"GIFT_ID: {gid}  count={cnt}  title={titles[gid]}")

        print(f"total: {len(msg_ids)}")

if __name__ == "__main__":
    asyncio.run(main())
