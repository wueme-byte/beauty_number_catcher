# Beauty Number Catcher

A fast sniper bot for catching **beauty numbers** on Telegram Unique Star Gifts (NFT upgrades).

When a Telegram gift collection is being minted, each upgraded gift gets a sequential serial number.
This bot monitors the minting stream in real time and fires an upgrade transaction at the exact moment
the target "beauty number" (e.g. `#100000`, `#336666`, `#777777`) is about to be assigned.

---

## How it works

1. **Monitor** — polls `GetUniqueStarGift` in a tight loop to detect new serial numbers as they appear.
2. **Preload** — a few numbers before the target, preloads payment forms for all prepared gifts via `GetPaymentForm`.
3. **Fire** — the instant the counter reaches `TARGET_NUM - 1`, sends all `SendStarsForm` requests concurrently to maximize the chance of landing the exact number.

---

## Project structure

```
new-sniper/
├── sniper.py          # Main sniper — monitors + fires
├── monitor.py         # Lightweight monitor to watch the counter live
├── find_gifts.py      # Scans your saved gifts: count per GIFT_ID + title, total upgradable
├── get_msgids.py      # Prints the MSG_IDS list of upgradable gifts with your GIFT_ID
├── config.py          # Your credentials and parameters (not committed)
└── config.example.py  # Template — copy to config.py and fill in
```

---

## Setup

### 1. Install dependencies

```bash
pip install pyrogram tgcrypto
```

### 2. Configure

```bash
cp config.example.py config.py
```

Edit `config.py`:

| Parameter | Description |
|---|---|
| `API_ID` / `API_HASH` | Telegram app credentials from [my.telegram.org](https://my.telegram.org) |
| `SESSION` | Pyrogram session name (any string, e.g. `"my_account"`) |
| `COLLECTION_SLUG` | Collection name slug, e.g. `"ViceCream"` |
| `GIFT_ID` | Internal ID of the gift you want to upgrade (from `find_gifts.py` output) |
| `TARGET_NUM` | The beauty number you want to catch |
| `MAX_UPGRADES` | How many gifts to spend (how many concurrent fire attempts) |
| `PRELOAD_AT` | How many numbers before target to preload payment forms (default: `12`) |
| `MSG_IDS` | List of `msg_id`s of your upgradable gifts (from `find_gifts.py`) |

### 3. Find your upgradable gifts

```bash
python find_gifts.py
```

It prints a summary of all your saved gifts (`GIFT_ID`, count, title).
Put the `GIFT_ID` of the gift you want to upgrade into `config.py`, then:

```bash
python get_msgids.py
```

Copy the printed `MSG_IDS` list into `config.py`.

### 4. Run the sniper

```bash
python sniper.py
```

On the first run Pyrogram will ask you to log in (phone number + code).
After that the session is cached and reused automatically.

---

## Monitoring only

To just watch the counter without firing:

```bash
python monitor.py
```

---

## Tips

- The closer `PRELOAD_AT` is to your target, the fresher the payment forms — but too close and you risk missing the window. `10–15` is a good default.
- Use `MAX_UPGRADES > 1` with multiple `MSG_IDS` to fire several upgrades simultaneously and increase hit probability.
- Run on a machine with low latency to Telegram's DC for best results.

---

## Requirements

- Python 3.9+
- [pyrogram](https://github.com/pyrogram/pyrogram)
- tgcrypto (for faster crypto)
