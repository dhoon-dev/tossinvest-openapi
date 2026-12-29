"""Ranking resource methods."""

from __future__ import annotations

from tossinvest._http import AsyncHTTPClient, SyncHTTPClient
from tossinvest.models import (
    InvestorTradingRankingResponse,
    MarketCountry,
    RankingDuration,
    RankingResponse,
    RankingType,
    parse_model,
)


class RankingsResource:
    """Synchronous ranking endpoints."""

    def __init__(self, http: SyncHTTPClient) -> None:
        self._http = http

    def get_rankings(
        self,
        *,
        ranking_type: RankingType,
        market_country: MarketCountry,
        duration: RankingDuration,
        exclude_investment_caution: bool | None = None,
        count: int | None = None,
    ) -> RankingResponse:
        """Rank stocks by trading activity or price change.

        Use a period other than ``realtime`` for gainers and losers. The count is
        capped at 100.

        Rate limit group: ``RANKING``. On ``429``, respect
        ``Retry-After`` or ``X-RateLimit-Reset`` before retrying.
        """
        result = self._http.request(
            "GET",
            "/api/v1/rankings",
            params={
                "type": ranking_type,
                "marketCountry": market_country,
                "duration": duration,
                "excludeInvestmentCaution": exclude_investment_caution,
                "count": count,
            },
        )
        return parse_model(RankingResponse, result)

    def get_investor_trading_rankings(
        self, *, count: int | None = None
    ) -> InvestorTradingRankingResponse:
        """Return Korean net buy and sell rankings by investor group.

        Rate limit group: ``RANKING``. On ``429``, respect
        ``Retry-After`` or ``X-RateLimit-Reset`` before retrying.
        """
        result = self._http.request(
            "GET",
            "/api/v1/rankings/investor-trading",
            params={"count": count},
        )
        return parse_model(InvestorTradingRankingResponse, result)


class AsyncRankingsResource:
    """Asynchronous ranking endpoints."""

    def __init__(self, http: AsyncHTTPClient) -> None:
        self._http = http

    async def get_rankings(
        self,
        *,
        ranking_type: RankingType,
        market_country: MarketCountry,
        duration: RankingDuration,
        exclude_investment_caution: bool | None = None,
        count: int | None = None,
    ) -> RankingResponse:
        """Rank stocks by trading activity or price change.

        Use a period other than ``realtime`` for gainers and losers. The count is
        capped at 100.

        Rate limit group: ``RANKING``. On ``429``, respect
        ``Retry-After`` or ``X-RateLimit-Reset`` before retrying.
        """
        result = await self._http.request(
            "GET",
            "/api/v1/rankings",
            params={
                "type": ranking_type,
                "marketCountry": market_country,
                "duration": duration,
                "excludeInvestmentCaution": exclude_investment_caution,
                "count": count,
            },
        )
        return parse_model(RankingResponse, result)

    async def get_investor_trading_rankings(
        self, *, count: int | None = None
    ) -> InvestorTradingRankingResponse:
        """Return Korean net buy and sell rankings by investor group.

        Rate limit group: ``RANKING``. On ``429``, respect
        ``Retry-After`` or ``X-RateLimit-Reset`` before retrying.
        """
        result = await self._http.request(
            "GET",
            "/api/v1/rankings/investor-trading",
            params={"count": count},
        )
        return parse_model(InvestorTradingRankingResponse, result)
