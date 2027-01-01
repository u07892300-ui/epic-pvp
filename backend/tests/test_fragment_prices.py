import asyncio
from types import SimpleNamespace

import httpx
import pytest
from fastapi.testclient import TestClient

from app import fragment_prices, main


def test_fragment_quote_parser_and_markup():
    quote = '<div class="tm-radio-desc icon-ton">1<span class="mini-frac">.0000</span></div>'
    assert fragment_prices._price_nano(quote) == 1_150_000_000
    for bad in ("", '<div class="icon-ton">NaN</div>', '<div class="icon-ton">-1</div>',
                '<div class="icon-ton">0</div>', '<div class="icon-ton">1</div><div class="icon-ton">2</div>'):
        with pytest.raises((fragment_prices.QuoteUnavailable, ValueError)):
            fragment_prices._price_nano(bad)


def test_fresh_quotes_are_cached_and_fail_closed(monkeypatch):
    requests = []
    time_now = [100.0]

    def handler(request):
        requests.append(request)
        if request.method == "GET":
            return httpx.Response(200, text='ajInit({"apiUrl":"\\/api?hash=fixture"})')
        assert b"method=updateStarsPrices" in request.content
        return httpx.Response(200, json={"cur_price": '<div class="icon-ton">1<span>.0</span></div>'})

    original = httpx.AsyncClient
    monkeypatch.setattr(fragment_prices.httpx, "AsyncClient", lambda **kwargs: original(transport=httpx.MockTransport(handler), **kwargs))
    monkeypatch.setattr(fragment_prices, "time", SimpleNamespace(monotonic=lambda: time_now[0]))
    fragment_prices._cache.clear()

    async def run():
        assert await fragment_prices.get_quotes([50, 50]) == {50: 1_150_000_000}
        assert await fragment_prices.get_quotes([50]) == {50: 1_150_000_000}
        assert len(requests) == 2
        time_now[0] += 61
        monkeypatch.setattr(fragment_prices.httpx, "AsyncClient", lambda **kwargs: original(
            transport=httpx.MockTransport(lambda request: httpx.Response(503)), **kwargs))
        with pytest.raises(fragment_prices.QuoteUnavailable):
            await fragment_prices.get_quotes([50])
    asyncio.run(run())
    fragment_prices._cache.clear()


def test_public_quote_endpoint_validates_and_handles_unavailable(monkeypatch):
    async def quote(quantities):
        assert quantities == [50, 100]
        return {50: 1_150_000_000, 100: 2_300_000_000}

    monkeypatch.setattr("app.api.public.get_quotes", quote)
    client = TestClient(main.app)
    result = client.get("/api/stars/quotes?quantity=50&quantity=100")
    assert result.status_code == 200
    assert result.json()["quotes"] == {"50": "1150000000", "100": "2300000000"}

    async def unavailable(_):
        raise fragment_prices.QuoteUnavailable()
    monkeypatch.setattr("app.api.public.get_quotes", unavailable)
    assert client.get("/api/stars/quotes?quantity=50").status_code == 503
