"""Jupiter Lend USDC base APY via Bitpont's filtered DefiLlama feed.

Search also matches other USDC-like assets. Pin both the pool and mint.
baseApy is already in percentage points, without incentive rewards.
"""
import json
import math

from collector.http import GetText

SERIES_ID = "jupiter-sol-usdc-base"
LABEL = "JUPITER USDC SOL APY"
URL = "https://www.bitpont.com/api/opportunities"
POOL = "solana:jupiter-lend:d783c8df-e2ed-44b4-8317-161ccc1b5f06"
MINT = "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"


async def fetch_usdc(get_text: GetText) -> dict:
    data = json.loads(await get_text(URL, params={
        "network": "solana", "category": "lend", "protocol": "jupiter-lend", "q": "USDC",
    }))
    if data.get("stale") is not False or data.get("error") or data.get("source") != "DefiLlama":
        raise ValueError("unavailable Jupiter opportunity feed")
    rows = [r for r in data["rows"] if r.get("id") == POOL]
    if len(rows) != 1:
        raise ValueError("expected one Jupiter USDC market")
    row = rows[0]
    if (row.get("tokens") != [MINT] or row.get("symbol") != "USDC"
            or row.get("network") != "solana" or row.get("protocol") != "jupiter-lend"
            or row.get("category") != "lend"):
        raise ValueError("unexpected Jupiter market identity")
    rate = row.get("baseApy")
    if type(rate) not in (int, float) or not math.isfinite(rate) or not 0 <= rate < 1000:
        raise ValueError("invalid Jupiter USDC base APY")
    return {"id": SERIES_ID, "label": LABEL, "value_pct": rate, "extra": {}}
