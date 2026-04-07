import asyncio
from datetime import datetime
from pyrogram import Client
from pyrogram.raw import functions, types
from pyrogram.errors import RPCError

from config import (
    API_ID, API_HASH, SESSION, COLLECTION_SLUG,
    MSG_IDS, TARGET_NUM, MAX_UPGRADES, PRELOAD_AT
)


async def main():
    msg_ids = MSG_IDS[:MAX_UPGRADES]
    if not msg_ids:
        print("❌ MSG_IDS is missed")
        return

    async with Client(SESSION, api_id=API_ID, api_hash=API_HASH) as app:
        info = await app.invoke(
            functions.payments.GetUniqueStarGift(slug=f"{COLLECTION_SLUG}-1")
        )
        current = info.gift.availability_issued

        print(f"[{datetime.now().strftime('%H:%M:%S')}] 🚀 Let's start sniping")
        print(f"   Current: #{current} | target: #{TARGET_NUM}")
        print(f"   NFT's: {len(msg_ids)} | Preload at #{TARGET_NUM - PRELOAD_AT}")

        forms = None

        while True:
            try:
                await app.invoke(
                    functions.payments.GetUniqueStarGift(
                        slug=f"{COLLECTION_SLUG}-{current + 1}"
                    )
                )
                current += 1
                ts = datetime.now().strftime('%H:%M:%S')
                print(f"[{ts}] → New number: #{current}")

                # 1. Первая предзагрузка (заранее)
                if current >= TARGET_NUM - PRELOAD_AT and forms is None:
                    print(f"[{ts}] 🔄 First preload form...")
                    forms = await preload_forms(app, msg_ids)

                # === ВЫСТРЕЛ ===
                if current == TARGET_NUM - 1:          # строгое равенство
                    ts = datetime.now().strftime('%H:%M:%S')
                    print(f"[{ts}] 🔥 #{current} — CATCH! trying get  #{TARGET_NUM}")
                    await fire(app, forms, msg_ids)
                    print(f"[{datetime.now().strftime('%H:%M:%S')}] 🎯 Stop fishing.")
                    break

            except RPCError:
                await asyncio.sleep(0.015)   # ещё быстрее
            except Exception as e:
                print(f"[{datetime.now().strftime('%H:%M:%S')}] ⚠️ TROUBLE: {e}")
                await asyncio.sleep(0.1)


async def preload_forms(app, msg_ids):
    async def load(msg_id):
        invoice = types.InputInvoiceStarGiftUpgrade(
            stargift=types.InputSavedStarGiftUser(msg_id=msg_id),
            keep_original_details=False,
        )
        try:
            form = await app.invoke(functions.payments.GetPaymentForm(invoice=invoice))
            print(f"   ✓ msg_id={msg_id} — form ready")
            return invoice, form
        except Exception as e:
            print(f"   ✗ msg_id={msg_id} — error form: {e}")
            return None

    results = await asyncio.gather(*[load(mid) for mid in msg_ids])
    return [r for r in results if r is not None]


async def fire(app, forms, msg_ids):
    async def send(invoice, form):
        result = await app.invoke(
            functions.payments.SendStarsForm(
                form_id=form.form_id,
                invoice=invoice,
            )
        )
        for update in getattr(getattr(result, "updates", None), "updates", []):
            action = getattr(getattr(update, "message", None), "action", None)
            if action and hasattr(action, "gift") and hasattr(action.gift, "num"):
                return action.gift.num
        return None

    results = await asyncio.gather(*[send(inv, frm) for inv, frm in forms], return_exceptions=True)

    for msg_id, res in zip(msg_ids, results):
        if isinstance(res, Exception):
            print(f"❌ msg_id={msg_id} → ERROR: {res}")
        elif res:
            print(f"✅ msg_id={msg_id} → WOW! GOT #{res}")
        else:
            print(f"⚠️  msg_id={msg_id} → updating done, number is not found")


if __name__ == "__main__":
    asyncio.run(main())
