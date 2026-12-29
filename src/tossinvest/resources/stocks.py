"""Stock information resource methods."""

from __future__ import annotations

from collections.abc import Sequence

from tossinvest._http import AsyncHTTPClient, SyncHTTPClient
from tossinvest.models import (
    CreditTradesResponse,
    ListedStock,
    ProgramTradesResponse,
    SecuritiesLendingResponse,
    SecurityType,
    ShortSellingResponse,
    StockInfo,
    StockInvestorTradingResponse,
    StockMarket,
    StockStatus,
    StockWarning,
    parse_model,
    parse_model_list,
)

from ._utils import comma_separated, path_segment, require_non_empty


class StocksResource:
    """Synchronous stock information endpoints."""

    def __init__(self, http: SyncHTTPClient) -> None:
        self._http = http

    def get_stocks(self, symbols: str | Sequence[str]) -> list[StockInfo]:
        """Return stock master records for one or more symbols.

        Rate limit group: ``STOCK``. On ``429``, respect ``Retry-After`` or
        ``X-RateLimit-Reset`` before retrying stock info endpoints.

        Args:
            symbols: One symbol, a comma-separated symbol string, or a sequence
                of symbols.

        Raises:
            TossInvestValidationError: An empty symbol sequence is provided.
            TossInvestAPIError: The API returns an error response.

        """
        result = self._http.request(
            "GET", "/api/v1/stocks", params={"symbols": comma_separated(symbols)}
        )
        return parse_model_list(StockInfo, result)

    def get_stock(self, symbol: str) -> StockInfo:
        """Return the first stock master record for one symbol.

        Rate limit group: ``STOCK``. On ``429``, respect ``Retry-After`` or
        ``X-RateLimit-Reset`` before retrying stock info endpoints.

        Args:
            symbol: Stock symbol accepted by the official API.

        Raises:
            TossInvestValidationError: ``symbol`` is empty.
            ValueError: The API returns an empty result list.
            TossInvestAPIError: The API returns an error response.

        """
        stocks = self.get_stocks(require_non_empty("symbol", symbol))
        if not stocks:
            msg = "The API returned no stock for the requested symbol."
            raise ValueError(msg)
        return stocks[0]

    def get_stock_warnings(self, symbol: str) -> list[StockWarning]:
        """Return trading warnings for a symbol.

        Rate limit group: ``STOCK``. On ``429``, respect ``Retry-After`` or
        ``X-RateLimit-Reset`` before retrying stock info endpoints.

        Args:
            symbol: Stock symbol accepted by the official API.

        Raises:
            TossInvestValidationError: ``symbol`` is empty.
            TossInvestAPIError: The API returns an error response.

        """
        result = self._http.request(
            "GET", f"/api/v1/stocks/{require_non_empty('symbol', symbol)}/warnings"
        )
        return parse_model_list(StockWarning, result)

    def list_stocks(
        self,
        *,
        market: StockMarket,
        status: StockStatus | None = None,
        security_type: SecurityType | None = None,
        common_share: bool | None = None,
    ) -> list[ListedStock]:
        """List stocks on one exchange. The default status is ACTIVE.

        Rate limit group: ``STOCK_ALL``. On ``429``, respect
        ``Retry-After`` or ``X-RateLimit-Reset`` before retrying.
        """
        result = self._http.request(
            "GET",
            "/api/v1/stocks/all",
            params={
                "market": market,
                "status": status,
                "securityType": security_type,
                "commonShare": common_share,
            },
        )
        return parse_model_list(ListedStock, result)

    def get_stock_investor_trading(
        self, symbol: str, *, count: int | None = None, until: str | None = None
    ) -> StockInvestorTradingResponse:
        """Return daily investor volumes for a Korean stock.

        Pass ``next_until`` as ``until`` for the next page (inclusive date).

        Rate limit group: ``STOCK_TRADING_TREND``. On ``429``, respect
        ``Retry-After`` or ``X-RateLimit-Reset`` before retrying.
        """
        symbol = path_segment("symbol", symbol)
        result = self._http.request(
            "GET",
            f"/api/v1/stocks/{symbol}/investor-trading",
            params={"count": count, "until": until},
        )
        return parse_model(StockInvestorTradingResponse, result)

    def get_stock_program_trades(
        self, symbol: str, *, count: int | None = None, until: str | None = None
    ) -> ProgramTradesResponse:
        """Return daily program trades for a Korean stock.

        Pass ``next_until`` as ``until`` for the next page (inclusive date).

        Rate limit group: ``STOCK_TRADING_TREND``. On ``429``, respect
        ``Retry-After`` or ``X-RateLimit-Reset`` before retrying.
        """
        symbol = path_segment("symbol", symbol)
        result = self._http.request(
            "GET",
            f"/api/v1/stocks/{symbol}/program-trades",
            params={"count": count, "until": until},
        )
        return parse_model(ProgramTradesResponse, result)

    def get_stock_short_selling(
        self, symbol: str, *, count: int | None = None, until: str | None = None
    ) -> ShortSellingResponse:
        """Return daily short sales for a Korean stock.

        Pass ``next_until`` as ``until`` for the next page (inclusive date).

        Rate limit group: ``STOCK_TRADING_TREND``. On ``429``, respect
        ``Retry-After`` or ``X-RateLimit-Reset`` before retrying.
        """
        symbol = path_segment("symbol", symbol)
        result = self._http.request(
            "GET",
            f"/api/v1/stocks/{symbol}/short-selling",
            params={"count": count, "until": until},
        )
        return parse_model(ShortSellingResponse, result)

    def get_stock_credit_trades(
        self, symbol: str, *, count: int | None = None, until: str | None = None
    ) -> CreditTradesResponse:
        """Return daily margin and stock loans for a Korean stock.

        Pass ``next_until`` as ``until`` for the next page (inclusive date).

        Rate limit group: ``STOCK_TRADING_TREND``. On ``429``, respect
        ``Retry-After`` or ``X-RateLimit-Reset`` before retrying.
        """
        symbol = path_segment("symbol", symbol)
        result = self._http.request(
            "GET",
            f"/api/v1/stocks/{symbol}/credit-trades",
            params={"count": count, "until": until},
        )
        return parse_model(CreditTradesResponse, result)

    def get_stock_securities_lending(
        self, symbol: str, *, count: int | None = None, until: str | None = None
    ) -> SecuritiesLendingResponse:
        """Return daily securities lending data for a Korean stock.

        Pass ``next_until`` as ``until`` for the next page (inclusive date).

        Rate limit group: ``STOCK_TRADING_TREND``. On ``429``, respect
        ``Retry-After`` or ``X-RateLimit-Reset`` before retrying.
        """
        symbol = path_segment("symbol", symbol)
        result = self._http.request(
            "GET",
            f"/api/v1/stocks/{symbol}/securities-lending",
            params={"count": count, "until": until},
        )
        return parse_model(SecuritiesLendingResponse, result)


class AsyncStocksResource:
    """Asynchronous stock information endpoints."""

    def __init__(self, http: AsyncHTTPClient) -> None:
        self._http = http

    async def get_stocks(self, symbols: str | Sequence[str]) -> list[StockInfo]:
        """Return stock master records for one or more symbols.

        Rate limit group: ``STOCK``. On ``429``, respect ``Retry-After`` or
        ``X-RateLimit-Reset`` before retrying stock info endpoints.

        Args:
            symbols: One symbol, a comma-separated symbol string, or a sequence
                of symbols.

        Raises:
            TossInvestValidationError: An empty symbol sequence is provided.
            TossInvestAPIError: The API returns an error response.

        """
        result = await self._http.request(
            "GET", "/api/v1/stocks", params={"symbols": comma_separated(symbols)}
        )
        return parse_model_list(StockInfo, result)

    async def get_stock(self, symbol: str) -> StockInfo:
        """Return the first stock master record for one symbol.

        Rate limit group: ``STOCK``. On ``429``, respect ``Retry-After`` or
        ``X-RateLimit-Reset`` before retrying stock info endpoints.

        Args:
            symbol: Stock symbol accepted by the official API.

        Raises:
            TossInvestValidationError: ``symbol`` is empty.
            ValueError: The API returns an empty result list.
            TossInvestAPIError: The API returns an error response.

        """
        stocks = await self.get_stocks(require_non_empty("symbol", symbol))
        if not stocks:
            msg = "The API returned no stock for the requested symbol."
            raise ValueError(msg)
        return stocks[0]

    async def get_stock_warnings(self, symbol: str) -> list[StockWarning]:
        """Return trading warnings for a symbol.

        Rate limit group: ``STOCK``. On ``429``, respect ``Retry-After`` or
        ``X-RateLimit-Reset`` before retrying stock info endpoints.

        Args:
            symbol: Stock symbol accepted by the official API.

        Raises:
            TossInvestValidationError: ``symbol`` is empty.
            TossInvestAPIError: The API returns an error response.

        """
        result = await self._http.request(
            "GET", f"/api/v1/stocks/{require_non_empty('symbol', symbol)}/warnings"
        )
        return parse_model_list(StockWarning, result)

    async def list_stocks(
        self,
        *,
        market: StockMarket,
        status: StockStatus | None = None,
        security_type: SecurityType | None = None,
        common_share: bool | None = None,
    ) -> list[ListedStock]:
        """List stocks on one exchange. The default status is ACTIVE.

        Rate limit group: ``STOCK_ALL``. On ``429``, respect
        ``Retry-After`` or ``X-RateLimit-Reset`` before retrying.
        """
        result = await self._http.request(
            "GET",
            "/api/v1/stocks/all",
            params={
                "market": market,
                "status": status,
                "securityType": security_type,
                "commonShare": common_share,
            },
        )
        return parse_model_list(ListedStock, result)

    async def get_stock_investor_trading(
        self, symbol: str, *, count: int | None = None, until: str | None = None
    ) -> StockInvestorTradingResponse:
        """Return daily investor volumes for a Korean stock.

        Pass ``next_until`` as ``until`` for the next page (inclusive date).

        Rate limit group: ``STOCK_TRADING_TREND``. On ``429``, respect
        ``Retry-After`` or ``X-RateLimit-Reset`` before retrying.
        """
        symbol = path_segment("symbol", symbol)
        result = await self._http.request(
            "GET",
            f"/api/v1/stocks/{symbol}/investor-trading",
            params={"count": count, "until": until},
        )
        return parse_model(StockInvestorTradingResponse, result)

    async def get_stock_program_trades(
        self, symbol: str, *, count: int | None = None, until: str | None = None
    ) -> ProgramTradesResponse:
        """Return daily program trades for a Korean stock.

        Pass ``next_until`` as ``until`` for the next page (inclusive date).

        Rate limit group: ``STOCK_TRADING_TREND``. On ``429``, respect
        ``Retry-After`` or ``X-RateLimit-Reset`` before retrying.
        """
        symbol = path_segment("symbol", symbol)
        result = await self._http.request(
            "GET",
            f"/api/v1/stocks/{symbol}/program-trades",
            params={"count": count, "until": until},
        )
        return parse_model(ProgramTradesResponse, result)

    async def get_stock_short_selling(
        self, symbol: str, *, count: int | None = None, until: str | None = None
    ) -> ShortSellingResponse:
        """Return daily short sales for a Korean stock.

        Pass ``next_until`` as ``until`` for the next page (inclusive date).

        Rate limit group: ``STOCK_TRADING_TREND``. On ``429``, respect
        ``Retry-After`` or ``X-RateLimit-Reset`` before retrying.
        """
        symbol = path_segment("symbol", symbol)
        result = await self._http.request(
            "GET",
            f"/api/v1/stocks/{symbol}/short-selling",
            params={"count": count, "until": until},
        )
        return parse_model(ShortSellingResponse, result)

    async def get_stock_credit_trades(
        self, symbol: str, *, count: int | None = None, until: str | None = None
    ) -> CreditTradesResponse:
        """Return daily margin and stock loans for a Korean stock.

        Pass ``next_until`` as ``until`` for the next page (inclusive date).

        Rate limit group: ``STOCK_TRADING_TREND``. On ``429``, respect
        ``Retry-After`` or ``X-RateLimit-Reset`` before retrying.
        """
        symbol = path_segment("symbol", symbol)
        result = await self._http.request(
            "GET",
            f"/api/v1/stocks/{symbol}/credit-trades",
            params={"count": count, "until": until},
        )
        return parse_model(CreditTradesResponse, result)

    async def get_stock_securities_lending(
        self, symbol: str, *, count: int | None = None, until: str | None = None
    ) -> SecuritiesLendingResponse:
        """Return daily securities lending data for a Korean stock.

        Pass ``next_until`` as ``until`` for the next page (inclusive date).

        Rate limit group: ``STOCK_TRADING_TREND``. On ``429``, respect
        ``Retry-After`` or ``X-RateLimit-Reset`` before retrying.
        """
        symbol = path_segment("symbol", symbol)
        result = await self._http.request(
            "GET",
            f"/api/v1/stocks/{symbol}/securities-lending",
            params={"count": count, "until": until},
        )
        return parse_model(SecuritiesLendingResponse, result)
