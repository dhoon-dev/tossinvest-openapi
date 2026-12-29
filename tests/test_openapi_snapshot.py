from __future__ import annotations

import json
from pathlib import Path

from tossinvest.async_client import AsyncTossInvestClient
from tossinvest.client import TossInvestClient
from tossinvest.resources import IMPLEMENTED_OPERATIONS
from tossinvest.resources.accounts import AccountsResource, AsyncAccountsResource
from tossinvest.resources.assets import AssetsResource, AsyncAssetsResource
from tossinvest.resources.conditional_orders import (
    AsyncConditionalOrdersResource,
    ConditionalOrdersResource,
)
from tossinvest.resources.market_data import AsyncMarketDataResource, MarketDataResource
from tossinvest.resources.market_indicators import (
    AsyncMarketIndicatorsResource,
    MarketIndicatorsResource,
)
from tossinvest.resources.market_info import AsyncMarketInfoResource, MarketInfoResource
from tossinvest.resources.orders import AsyncOrdersResource, OrdersResource
from tossinvest.resources.rankings import AsyncRankingsResource, RankingsResource
from tossinvest.resources.sectors import AsyncSectorsResource, SectorsResource
from tossinvest.resources.stocks import AsyncStocksResource, StocksResource
from tossinvest.resources.transactions import AsyncTransactionsResource, TransactionsResource


def test_implemented_operations_match_snapshot() -> None:
    snapshot_path = Path(__file__).with_name("openapi_operations_snapshot.json")
    snapshot = json.loads(snapshot_path.read_text())
    implemented = {
        operation_id: {
            "method": method,
            "path": path,
            "account_required": account_required,
        }
        for operation_id, (method, path, account_required) in IMPLEMENTED_OPERATIONS.items()
    }
    expected = {
        operation_id: {
            "method": details["method"],
            "path": details["path"],
            "account_required": details["account_required"],
        }
        for operation_id, details in snapshot.items()
        if operation_id != "issueOAuth2Token"
    }

    assert implemented == expected


def test_snapshot_records_required_parameters() -> None:
    snapshot_path = Path(__file__).with_name("openapi_operations_snapshot.json")
    snapshot = json.loads(snapshot_path.read_text())

    assert snapshot["getPrices"]["required_query"] == ["symbols"]
    assert snapshot["getCandles"]["required_query"] == ["symbol", "interval"]
    assert snapshot["listStocks"]["required_query"] == ["market"]
    assert snapshot["getRankings"]["required_query"] == ["type", "marketCountry", "duration"]
    assert snapshot["getSector"]["required_query"] == ["marketCountry"]
    assert snapshot["getMarketIndicatorCandles"]["required_query"] == ["interval"]
    assert snapshot["getConditionalOrders"]["required_query"] == ["status"]
    assert snapshot["getOrders"]["required_query"] == ["status"]
    assert snapshot["getBuyingPower"]["required_query"] == ["currency"]


def test_public_api_docstrings_include_rate_limit_groups() -> None:
    docstring_groups = {
        (TossInvestClient, "get_access_token"): "AUTH",
        (TossInvestClient, "request"): "depends on the target endpoint",
        (AsyncTossInvestClient, "get_access_token"): "AUTH",
        (AsyncTossInvestClient, "request"): "depends on the target endpoint",
        (AccountsResource, "list_accounts"): "ACCOUNT",
        (AccountsResource, "get_accounts"): "ACCOUNT",
        (AsyncAccountsResource, "list_accounts"): "ACCOUNT",
        (AsyncAccountsResource, "get_accounts"): "ACCOUNT",
        (MarketDataResource, "get_orderbook"): "MARKET_DATA",
        (MarketDataResource, "get_prices"): "MARKET_DATA",
        (MarketDataResource, "get_price"): "MARKET_DATA",
        (MarketDataResource, "get_trades"): "MARKET_DATA",
        (MarketDataResource, "get_price_limit"): "MARKET_DATA",
        (MarketDataResource, "get_candles"): "MARKET_DATA_CHART",
        (AsyncMarketDataResource, "get_orderbook"): "MARKET_DATA",
        (AsyncMarketDataResource, "get_prices"): "MARKET_DATA",
        (AsyncMarketDataResource, "get_price"): "MARKET_DATA",
        (AsyncMarketDataResource, "get_trades"): "MARKET_DATA",
        (AsyncMarketDataResource, "get_price_limit"): "MARKET_DATA",
        (AsyncMarketDataResource, "get_candles"): "MARKET_DATA_CHART",
        (StocksResource, "get_stocks"): "STOCK",
        (StocksResource, "get_stock"): "STOCK",
        (StocksResource, "get_stock_warnings"): "STOCK",
        (AsyncStocksResource, "get_stocks"): "STOCK",
        (AsyncStocksResource, "get_stock"): "STOCK",
        (AsyncStocksResource, "get_stock_warnings"): "STOCK",
        (StocksResource, "list_stocks"): "STOCK_ALL",
        (StocksResource, "get_stock_investor_trading"): "STOCK_TRADING_TREND",
        (StocksResource, "get_stock_program_trades"): "STOCK_TRADING_TREND",
        (StocksResource, "get_stock_short_selling"): "STOCK_TRADING_TREND",
        (StocksResource, "get_stock_credit_trades"): "STOCK_TRADING_TREND",
        (StocksResource, "get_stock_securities_lending"): "STOCK_TRADING_TREND",
        (AsyncStocksResource, "list_stocks"): "STOCK_ALL",
        (AsyncStocksResource, "get_stock_investor_trading"): "STOCK_TRADING_TREND",
        (AsyncStocksResource, "get_stock_program_trades"): "STOCK_TRADING_TREND",
        (AsyncStocksResource, "get_stock_short_selling"): "STOCK_TRADING_TREND",
        (AsyncStocksResource, "get_stock_credit_trades"): "STOCK_TRADING_TREND",
        (AsyncStocksResource, "get_stock_securities_lending"): "STOCK_TRADING_TREND",
        (RankingsResource, "get_rankings"): "RANKING",
        (RankingsResource, "get_investor_trading_rankings"): "RANKING",
        (AsyncRankingsResource, "get_rankings"): "RANKING",
        (AsyncRankingsResource, "get_investor_trading_rankings"): "RANKING",
        (MarketIndicatorsResource, "get_prices"): "MARKET_INDICATOR",
        (MarketIndicatorsResource, "get_candles"): "MARKET_INDICATOR_CHART",
        (MarketIndicatorsResource, "get_investor_trading"): "MARKET_INDICATOR",
        (AsyncMarketIndicatorsResource, "get_prices"): "MARKET_INDICATOR",
        (AsyncMarketIndicatorsResource, "get_candles"): "MARKET_INDICATOR_CHART",
        (AsyncMarketIndicatorsResource, "get_investor_trading"): "MARKET_INDICATOR",
        (SectorsResource, "list_sectors"): "SECTOR",
        (SectorsResource, "get_sector_rankings"): "SECTOR_RANKING",
        (SectorsResource, "get_sector"): "SECTOR",
        (SectorsResource, "get_sector_stocks"): "SECTOR",
        (SectorsResource, "get_sector_etfs"): "SECTOR",
        (AsyncSectorsResource, "list_sectors"): "SECTOR",
        (AsyncSectorsResource, "get_sector_rankings"): "SECTOR_RANKING",
        (AsyncSectorsResource, "get_sector"): "SECTOR",
        (AsyncSectorsResource, "get_sector_stocks"): "SECTOR",
        (AsyncSectorsResource, "get_sector_etfs"): "SECTOR",
        (TransactionsResource, "get_transactions"): "TRANSACTION",
        (AsyncTransactionsResource, "get_transactions"): "TRANSACTION",
        (ConditionalOrdersResource, "create_conditional_order"): "CONDITIONAL_ORDER",
        (ConditionalOrdersResource, "list_conditional_orders"): "CONDITIONAL_ORDER_HISTORY",
        (ConditionalOrdersResource, "get_conditional_order"): "CONDITIONAL_ORDER_HISTORY",
        (ConditionalOrdersResource, "modify_conditional_order"): "CONDITIONAL_ORDER",
        (ConditionalOrdersResource, "cancel_conditional_order"): "CONDITIONAL_ORDER",
        (AsyncConditionalOrdersResource, "create_conditional_order"): "CONDITIONAL_ORDER",
        (AsyncConditionalOrdersResource, "list_conditional_orders"): "CONDITIONAL_ORDER_HISTORY",
        (AsyncConditionalOrdersResource, "get_conditional_order"): "CONDITIONAL_ORDER_HISTORY",
        (AsyncConditionalOrdersResource, "modify_conditional_order"): "CONDITIONAL_ORDER",
        (AsyncConditionalOrdersResource, "cancel_conditional_order"): "CONDITIONAL_ORDER",
        (MarketInfoResource, "get_exchange_rate"): "MARKET_INFO",
        (MarketInfoResource, "get_kr_market_calendar"): "MARKET_INFO",
        (MarketInfoResource, "get_us_market_calendar"): "MARKET_INFO",
        (AsyncMarketInfoResource, "get_exchange_rate"): "MARKET_INFO",
        (AsyncMarketInfoResource, "get_kr_market_calendar"): "MARKET_INFO",
        (AsyncMarketInfoResource, "get_us_market_calendar"): "MARKET_INFO",
        (AssetsResource, "get_holdings"): "ASSET",
        (AsyncAssetsResource, "get_holdings"): "ASSET",
        (OrdersResource, "list_orders"): "ORDER_HISTORY",
        (OrdersResource, "create_order"): "ORDER",
        (OrdersResource, "get_order"): "ORDER_HISTORY",
        (OrdersResource, "modify_order"): "ORDER",
        (OrdersResource, "cancel_order"): "ORDER",
        (OrdersResource, "get_buying_power"): "ORDER_INFO",
        (OrdersResource, "get_sellable_quantity"): "ORDER_INFO",
        (OrdersResource, "get_commissions"): "ORDER_INFO",
        (AsyncOrdersResource, "list_orders"): "ORDER_HISTORY",
        (AsyncOrdersResource, "create_order"): "ORDER",
        (AsyncOrdersResource, "get_order"): "ORDER_HISTORY",
        (AsyncOrdersResource, "modify_order"): "ORDER",
        (AsyncOrdersResource, "cancel_order"): "ORDER",
        (AsyncOrdersResource, "get_buying_power"): "ORDER_INFO",
        (AsyncOrdersResource, "get_sellable_quantity"): "ORDER_INFO",
        (AsyncOrdersResource, "get_commissions"): "ORDER_INFO",
    }

    for (resource_class, method_name), group in docstring_groups.items():
        docstring = getattr(resource_class, method_name).__doc__ or ""
        assert group in docstring
        assert "429" in docstring
        assert "Retry-After" in docstring
        assert "X-RateLimit-Reset" in docstring
