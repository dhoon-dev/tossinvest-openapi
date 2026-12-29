"""Sector resource methods."""

from __future__ import annotations

from tossinvest._http import AsyncHTTPClient, SyncHTTPClient
from tossinvest.models import (
    MarketCountry,
    SectorDetailResponse,
    SectorEtfsResponse,
    SectorRankingDuration,
    SectorRankingResponse,
    SectorRankingType,
    SectorsResponse,
    SectorStocksResponse,
    parse_model,
)

from ._utils import path_segment


class SectorsResource:
    """Synchronous sector endpoints."""

    def __init__(self, http: SyncHTTPClient) -> None:
        self._http = http

    def list_sectors(self) -> SectorsResponse:
        """Return the sector hierarchy across markets.

        Rate limit group: ``SECTOR``. On ``429``, respect
        ``Retry-After`` or ``X-RateLimit-Reset`` before retrying.
        """
        result = self._http.request("GET", "/api/v1/sectors")
        return parse_model(SectorsResponse, result)

    def get_sector_rankings(
        self,
        *,
        ranking_type: SectorRankingType,
        market_country: MarketCountry,
        duration: SectorRankingDuration,
    ) -> SectorRankingResponse:
        """Rank sectors by gains or trading amount.

        Rate limit group: ``SECTOR_RANKING``. On ``429``, respect
        ``Retry-After`` or ``X-RateLimit-Reset`` before retrying.
        """
        result = self._http.request(
            "GET",
            "/api/v1/sectors/rankings",
            params={"type": ranking_type, "marketCountry": market_country, "duration": duration},
        )
        return parse_model(SectorRankingResponse, result)

    def get_sector(self, sector_id: str, *, market_country: MarketCountry) -> SectorDetailResponse:
        """Return the sector description and performance in one market.

        Rate limit group: ``SECTOR``. On ``429``, respect
        ``Retry-After`` or ``X-RateLimit-Reset`` before retrying.
        """
        sector_id = path_segment("sector_id", sector_id)
        result = self._http.request(
            "GET",
            f"/api/v1/sectors/{sector_id}",
            params={"marketCountry": market_country},
        )
        return parse_model(SectorDetailResponse, result)

    def get_sector_stocks(
        self, sector_id: str, *, market_country: MarketCountry
    ) -> SectorStocksResponse:
        """Return sector constituents in one market.

        Rate limit group: ``SECTOR``. On ``429``, respect
        ``Retry-After`` or ``X-RateLimit-Reset`` before retrying.
        """
        sector_id = path_segment("sector_id", sector_id)
        result = self._http.request(
            "GET",
            f"/api/v1/sectors/{sector_id}/stocks",
            params={"marketCountry": market_country},
        )
        return parse_model(SectorStocksResponse, result)

    def get_sector_etfs(
        self, sector_id: str, *, market_country: MarketCountry
    ) -> SectorEtfsResponse:
        """Return related ETFs in one market.

        Rate limit group: ``SECTOR``. On ``429``, respect
        ``Retry-After`` or ``X-RateLimit-Reset`` before retrying.
        """
        sector_id = path_segment("sector_id", sector_id)
        result = self._http.request(
            "GET",
            f"/api/v1/sectors/{sector_id}/etfs",
            params={"marketCountry": market_country},
        )
        return parse_model(SectorEtfsResponse, result)


class AsyncSectorsResource:
    """Asynchronous sector endpoints."""

    def __init__(self, http: AsyncHTTPClient) -> None:
        self._http = http

    async def list_sectors(self) -> SectorsResponse:
        """Return the sector hierarchy across markets.

        Rate limit group: ``SECTOR``. On ``429``, respect
        ``Retry-After`` or ``X-RateLimit-Reset`` before retrying.
        """
        result = await self._http.request("GET", "/api/v1/sectors")
        return parse_model(SectorsResponse, result)

    async def get_sector_rankings(
        self,
        *,
        ranking_type: SectorRankingType,
        market_country: MarketCountry,
        duration: SectorRankingDuration,
    ) -> SectorRankingResponse:
        """Rank sectors by gains or trading amount.

        Rate limit group: ``SECTOR_RANKING``. On ``429``, respect
        ``Retry-After`` or ``X-RateLimit-Reset`` before retrying.
        """
        result = await self._http.request(
            "GET",
            "/api/v1/sectors/rankings",
            params={"type": ranking_type, "marketCountry": market_country, "duration": duration},
        )
        return parse_model(SectorRankingResponse, result)

    async def get_sector(
        self, sector_id: str, *, market_country: MarketCountry
    ) -> SectorDetailResponse:
        """Return the sector description and performance in one market.

        Rate limit group: ``SECTOR``. On ``429``, respect
        ``Retry-After`` or ``X-RateLimit-Reset`` before retrying.
        """
        sector_id = path_segment("sector_id", sector_id)
        result = await self._http.request(
            "GET",
            f"/api/v1/sectors/{sector_id}",
            params={"marketCountry": market_country},
        )
        return parse_model(SectorDetailResponse, result)

    async def get_sector_stocks(
        self, sector_id: str, *, market_country: MarketCountry
    ) -> SectorStocksResponse:
        """Return sector constituents in one market.

        Rate limit group: ``SECTOR``. On ``429``, respect
        ``Retry-After`` or ``X-RateLimit-Reset`` before retrying.
        """
        sector_id = path_segment("sector_id", sector_id)
        result = await self._http.request(
            "GET",
            f"/api/v1/sectors/{sector_id}/stocks",
            params={"marketCountry": market_country},
        )
        return parse_model(SectorStocksResponse, result)

    async def get_sector_etfs(
        self, sector_id: str, *, market_country: MarketCountry
    ) -> SectorEtfsResponse:
        """Return related ETFs in one market.

        Rate limit group: ``SECTOR``. On ``429``, respect
        ``Retry-After`` or ``X-RateLimit-Reset`` before retrying.
        """
        sector_id = path_segment("sector_id", sector_id)
        result = await self._http.request(
            "GET",
            f"/api/v1/sectors/{sector_id}/etfs",
            params={"marketCountry": market_country},
        )
        return parse_model(SectorEtfsResponse, result)
