import time
import requests

BOOSTS_URL = "https://api.dexscreener.com/token-boosts/top/v1"
TOKEN_URL = "https://api.dexscreener.com/latest/dex/tokens/{address}"

CACHE_SECONDS = 60
_cache = {"timestamp": 0.0, "data": None}


def _get_pair_info(token_address, chain_id=None):
    """Return the most liquid pair for a token, optionally on a specific chain."""
    resp = requests.get(TOKEN_URL.format(address=token_address), timeout=10)
    resp.raise_for_status()
    pairs = resp.json().get("pairs") or []

    if chain_id:
        pairs = [p for p in pairs if p.get("chainId") == chain_id]
    if not pairs:
        return None

    # Pick the most liquid pair as the main market for this token
    pair = max(pairs, key=lambda p: (p.get("liquidity") or {}).get("usd") or 0)

    return {
        "name": pair["baseToken"]["name"],
        "symbol": pair["baseToken"]["symbol"],
        "chain": pair.get("chainId", "unknown"),
        "price_usd": pair.get("priceUsd"),
        "change_24h": (pair.get("priceChange") or {}).get("h24"),
        "volume_24h": (pair.get("volume") or {}).get("h24"),
        "liquidity_usd": (pair.get("liquidity") or {}).get("usd"),
        "url": pair.get("url"),
    }


def fetch_boosted_tokens(limit=5):
    """
    Return up to `limit` boosted tokens with pair data.
    Boosted tokens are paid promotions, so callers must label them as such.
    Results are cached for CACHE_SECONDS to avoid rate limits.
    """
    now = time.time()
    if _cache["data"] is not None and now - _cache["timestamp"] < CACHE_SECONDS:
        return _cache["data"]

    resp = requests.get(BOOSTS_URL, timeout=10)
    resp.raise_for_status()
    entries = resp.json()

    results = []
    seen = set()
    for entry in entries:
        address = entry.get("tokenAddress")
        chain_id = entry.get("chainId")
        if not address or address in seen:
            continue
        seen.add(address)

        info = _get_pair_info(address, chain_id)
        if info:
            results.append(info)
        if len(results) >= limit:
            break

    _cache["timestamp"] = now
    _cache["data"] = results
    return results