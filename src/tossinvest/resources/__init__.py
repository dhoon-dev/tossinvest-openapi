"""Operation metadata used to keep resource methods aligned with OpenAPI."""

from __future__ import annotations

from types import MappingProxyType

IMPLEMENTED_OPERATIONS = MappingProxyType(
    {
        "getOrderbook": ("GET", "/api/v1/orderbook", False),
        "getPrices": ("GET", "/api/v1/prices", False),
        "getTrades": ("GET", "/api/v1/trades", False),
        "getPriceLimit": ("GET", "/api/v1/price-limits", False),
        "getCandles": ("GET", "/api/v1/candles", False),
        "getStocks": ("GET", "/api/v1/stocks", False),
        "listStocks": ("GET", "/api/v1/stocks/all", False),
        "getStockWarnings": ("GET", "/api/v1/stocks/{symbol}/warnings", False),
        "getStockInvestorTrading": ("GET", "/api/v1/stocks/{symbol}/investor-trading", False),
        "getStockProgramTrades": ("GET", "/api/v1/stocks/{symbol}/program-trades", False),
        "getStockShortSelling": ("GET", "/api/v1/stocks/{symbol}/short-selling", False),
        "getStockCreditTrades": ("GET", "/api/v1/stocks/{symbol}/credit-trades", False),
        "getStockSecuritiesLending": ("GET", "/api/v1/stocks/{symbol}/securities-lending", False),
        "getExchangeRate": ("GET", "/api/v1/exchange-rate", False),
        "getKrMarketCalendar": ("GET", "/api/v1/market-calendar/KR", False),
        "getUsMarketCalendar": ("GET", "/api/v1/market-calendar/US", False),
        "getRankings": ("GET", "/api/v1/rankings", False),
        "getInvestorTradingRankings": ("GET", "/api/v1/rankings/investor-trading", False),
        "getMarketIndicatorPrices": ("GET", "/api/v1/market-indicators/prices", False),
        "getMarketIndicatorCandles": ("GET", "/api/v1/market-indicators/{symbol}/candles", False),
        "getMarketIndicatorInvestorTrading": (
            "GET",
            "/api/v1/market-indicators/{symbol}/investor-trading",
            False,
        ),
        "listSectors": ("GET", "/api/v1/sectors", False),
        "getSectorRankings": ("GET", "/api/v1/sectors/rankings", False),
        "getSector": ("GET", "/api/v1/sectors/{sectorId}", False),
        "getSectorStocks": ("GET", "/api/v1/sectors/{sectorId}/stocks", False),
        "getSectorEtfs": ("GET", "/api/v1/sectors/{sectorId}/etfs", False),
        "getAccounts": ("GET", "/api/v1/accounts", False),
        "getHoldings": ("GET", "/api/v1/holdings", True),
        "getTransactions": ("GET", "/api/v1/transactions", True),
        "getOrders": ("GET", "/api/v1/orders", True),
        "createOrder": ("POST", "/api/v1/orders", True),
        "getOrder": ("GET", "/api/v1/orders/{orderId}", True),
        "modifyOrder": ("POST", "/api/v1/orders/{orderId}/modify", True),
        "cancelOrder": ("POST", "/api/v1/orders/{orderId}/cancel", True),
        "createConditionalOrder": ("POST", "/api/v1/conditional-orders", True),
        "getConditionalOrders": ("GET", "/api/v1/conditional-orders", True),
        "getConditionalOrder": ("GET", "/api/v1/conditional-orders/{conditionalOrderId}", True),
        "cancelConditionalOrder": (
            "DELETE",
            "/api/v1/conditional-orders/{conditionalOrderId}",
            True,
        ),
        "modifyConditionalOrder": (
            "POST",
            "/api/v1/conditional-orders/{conditionalOrderId}/modify",
            True,
        ),
        "getBuyingPower": ("GET", "/api/v1/buying-power", True),
        "getSellableQuantity": ("GET", "/api/v1/sellable-quantity", True),
        "getCommissions": ("GET", "/api/v1/commissions", True),
    }
)

__all__ = ["IMPLEMENTED_OPERATIONS"]
