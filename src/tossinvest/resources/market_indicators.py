"""Market indicator resource methods."""

from __future__ import annotations

from collections.abc import Sequence

from tossinvest._http import AsyncHTTPClient, SyncHTTPClient
from tossinvest.models import (
    CandleInterval,
    InvestorTradingInterval,
    InvestorTradingResponse,
    MarketIndicatorCandlePageResponse,
    MarketIndicatorPriceResponse,
    parse_model,
    parse_model_list,
)

from ._utils import comma_separated, path_segment


class MarketIndicatorsResource:
    """Synchronous market indicator endpoints."""

    def __init__(self, http: SyncHTTPClient) -> None:
        self._http = http

    def get_prices(self, symbols: str | Sequence[str]) -> list[MarketIndicatorPriceResponse]:
        """Return index levels or Korean government bond yields.

        Pass a comma-separated string or sequence of indicator symbols.

        Rate limit group: ``MARKET_INDICATOR``. On ``429``, respect
        ``Retry-After`` or ``X-RateLimit-Reset`` before retrying.
        """
        result = self._http.request(
            "GET",
            "/api/v1/market-indicators/prices",
            params={"symbols": comma_separated(symbols)},
        )
        return parse_model_list(MarketIndicatorPriceResponse, result)

    def get_candles(
        self,
        symbol: str,
        *,
        interval: CandleInterval,
        count: int | None = None,
        before: str | None = None,
    ) -> MarketIndicatorCandlePageResponse:
        """Return index or government bond candles.

        Minute bars are available only for indices. Pass ``next_before`` as ``before``
        to continue.

        Rate limit group: ``MARKET_INDICATOR_CHART``. On ``429``, respect
        ``Retry-After`` or ``X-RateLimit-Reset`` before retrying.
        """
        symbol = path_segment("symbol", symbol)
        result = self._http.request(
            "GET",
            f"/api/v1/market-indicators/{symbol}/candles",
            params={"interval": interval, "count": count, "before": before},
        )
        return parse_model(MarketIndicatorCandlePageResponse, result)

    def get_investor_trading(
        self,
        symbol: str,
        *,
        interval: InvestorTradingInterval,
        count: int | None = None,
        until: str | None = None,
    ) -> InvestorTradingResponse:
        """Return trading amounts by investor group for KOSPI or KOSDAQ.

        Pass ``next_until`` as ``until`` for the next page (inclusive date).

        Rate limit group: ``MARKET_INDICATOR``. On ``429``, respect
        ``Retry-After`` or ``X-RateLimit-Reset`` before retrying.
        """
        symbol = path_segment("symbol", symbol)
        result = self._http.request(
            "GET",
            f"/api/v1/market-indicators/{symbol}/investor-trading",
            params={"interval": interval, "count": count, "until": until},
        )
        return parse_model(InvestorTradingResponse, result)


class AsyncMarketIndicatorsResource:
    """Asynchronous market indicator endpoints."""

    def __init__(self, http: AsyncHTTPClient) -> None:
        self._http = http

    async def get_prices(self, symbols: str | Sequence[str]) -> list[MarketIndicatorPriceResponse]:
        """Return index levels or Korean government bond yields.

        Pass a comma-separated string or sequence of indicator symbols.

        Rate limit group: ``MARKET_INDICATOR``. On ``429``, respect
        ``Retry-After`` or ``X-RateLimit-Reset`` before retrying.
        """
        result = await self._http.request(
            "GET",
            "/api/v1/market-indicators/prices",
            params={"symbols": comma_separated(symbols)},
        )
        return parse_model_list(MarketIndicatorPriceResponse, result)

    async def get_candles(
        self,
        symbol: str,
        *,
        interval: CandleInterval,
        count: int | None = None,
        before: str | None = None,
    ) -> MarketIndicatorCandlePageResponse:
        """Return index or government bond candles.

        Minute bars are available only for indices. Pass ``next_before`` as ``before``
        to continue.

        Rate limit group: ``MARKET_INDICATOR_CHART``. On ``429``, respect
        ``Retry-After`` or ``X-RateLimit-Reset`` before retrying.
        """
        symbol = path_segment("symbol", symbol)
        result = await self._http.request(
            "GET",
            f"/api/v1/market-indicators/{symbol}/candles",
            params={"interval": interval, "count": count, "before": before},
        )
        return parse_model(MarketIndicatorCandlePageResponse, result)

    async def get_investor_trading(
        self,
        symbol: str,
        *,
        interval: InvestorTradingInterval,
        count: int | None = None,
        until: str | None = None,
    ) -> InvestorTradingResponse:
        """Return trading amounts by investor group for KOSPI or KOSDAQ.

        Pass ``next_until`` as ``until`` for the next page (inclusive date).

        Rate limit group: ``MARKET_INDICATOR``. On ``429``, respect
        ``Retry-After`` or ``X-RateLimit-Reset`` before retrying.
        """
        symbol = path_segment("symbol", symbol)
        result = await self._http.request(
            "GET",
            f"/api/v1/market-indicators/{symbol}/investor-trading",
            params={"interval": interval, "count": count, "until": until},
        )
        return parse_model(InvestorTradingResponse, result)
