"""Read Fragment's public Stars quotes; never initiate a purchase."""
import asyncio
import re
import time
from decimal import Decimal, InvalidOperation, ROUND_CEILING
from html.parser import HTMLParser

import httpx

BASE_URL = "https://fragment.com"
QUOTE_TTL_SECONDS = 60
MIN_STARS, MAX_STARS = 50, 20000
MARKUP = Decimal("1.15")
_cache: dict[int, tuple[float, int]] = {}
_lock = asyncio.Lock()


class QuoteUnavailable(Exception):
    pass


class _TonPriceParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.depth = 0
        self.parts = []
        self.found = False

    def handle_starttag(self, tag, attrs):
        if self.depth:
            self.depth += 1
        elif "icon-ton" in dict(attrs).get("class", "").split():
            if self.found:
                raise ValueError("Multiple TON amounts")
            self.found = True
            self.depth = 1

    def handle_endtag(self, tag):
        if self.depth:
            self.depth -= 1

    def handle_data(self, data):
        if self.depth:
            self.parts.append(data)


def _price_nano(fragment_html: str) -> int:
    parser = _TonPriceParser()
    parser.feed(fragment_html)
    value = "".join(parser.parts).strip().replace(",", "")
    if not parser.found or not re.fullmatch(r"\d+(?:\.\d{1,9})?", value):
        raise QuoteUnavailable("Invalid Fragment quote")
    try:
        amount = Decimal(value)
        if not amount.is_finite() or amount <= 0 or amount > 1_000_000:
            raise QuoteUnavailable("Invalid Fragment quote")
        return int((amount * MARKUP * 1_000_000_000).to_integral_value(rounding=ROUND_CEILING))
    except InvalidOperation as exc:
        raise QuoteUnavailable("Invalid Fragment quote") from exc


async def get_quotes(quantities: list[int]) -> dict[int, int]:
    """Return marked-up nanoton values, using only fresh, validated quotes."""
    try:
        return await asyncio.wait_for(_get_quotes(quantities), timeout=20)
    except TimeoutError as exc:
        raise QuoteUnavailable("Fragment quote timed out") from exc


async def _get_quotes(quantities: list[int]) -> dict[int, int]:
    unique = list(dict.fromkeys(quantities))
    if not unique or len(unique) > 20 or any(type(q) is not int or not MIN_STARS <= q <= MAX_STARS for q in unique):
        raise ValueError("Invalid Stars quantity")
    async with _lock:
        now = time.monotonic()
        missing = [q for q in unique if q not in _cache or now - _cache[q][0] >= QUOTE_TTL_SECONDS]
        if missing:
            try:
                async with httpx.AsyncClient(headers={"User-Agent": "Mozilla/5.0"}, timeout=10) as client:
                    page = await client.get(f"{BASE_URL}/stars/buy")
                    page.raise_for_status()
                    match = re.search(r"api\?hash=([A-Za-z0-9]+)", page.text.replace("\\/", "/"))
                    if not match:
                        raise QuoteUnavailable("Fragment quote endpoint unavailable")
                    url = f"{BASE_URL}/api?hash={match.group(1)}"
                    headers = {"Referer": f"{BASE_URL}/stars/buy", "X-Requested-With": "XMLHttpRequest"}
                    semaphore = asyncio.Semaphore(3)

                    async def fetch(quantity):
                        async with semaphore:
                            response = await client.post(url, headers=headers, data={
                                "method": "updateStarsPrices", "stars": "0", "quantity": str(quantity),
                            })
                        response.raise_for_status()
                        data = response.json()
                        if not isinstance(data, dict) or data.get("error") or not isinstance(data.get("cur_price"), str):
                            raise QuoteUnavailable("Fragment quote unavailable")
                        return quantity, _price_nano(data["cur_price"])

                    fresh = await asyncio.gather(*(fetch(q) for q in missing))
            except (httpx.HTTPError, ValueError, KeyError, TypeError) as exc:
                raise QuoteUnavailable("Fragment quote unavailable") from exc
            now = time.monotonic()
            for quantity, price in fresh:
                _cache[quantity] = (now, price)
            while len(_cache) > 128:
                oldest_unused = next(q for q in _cache if q not in unique)
                del _cache[oldest_unused]
        return {q: _cache[q][1] for q in unique}
