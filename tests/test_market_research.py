from __future__ import annotations

import pytest
from pytest_httpx import HTTPXMock

from tossinvest import AsyncTossInvestClient

from .conftest import BASE_URL, add_api_response, add_token_response, make_client

API = f"{BASE_URL}/api/v1"


def test_list_stocks_and_provisional_volumes(httpx_mock: HTTPXMock) -> None:
    add_token_response(httpx_mock)
    add_api_response(
        httpx_mock,
        method="GET",
        url=f"{API}/stocks/all?market=KOSPI&status=ACTIVE&securityType=ETF&commonShare=false",
        result=[
            {
                "symbol": "069500",
                "name": "Index fund",
                "securityType": "ETF",
                "isCommonShare": False,
                "isinCode": "KR7069500007",
            }
        ],
    )
    volume = {"buyVolume": "10", "sellVolume": "12", "netBuyVolume": "-2"}
    record = {
        "date": "2026-09-16",
        "updatedAt": "2026-09-16T11:00:00+09:00",
        "foreigner": volume,
        "institution": {**volume, "breakdown": None},
        "individual": None,
    }
    add_api_response(
        httpx_mock,
        method="GET",
        url=f"{API}/stocks/069500/investor-trading?count=1&until=2026-09-16",
        result={"records": [record], "nextUntil": "2026-09-15"},
    )
    with make_client() as client:
        stocks = client.stocks.list_stocks(
            market="KOSPI", status="ACTIVE", security_type="ETF", common_share=False
        )
        page = client.stocks.get_stock_investor_trading(
            stocks[0].symbol, count=1, until="2026-09-16"
        )
    assert not stocks[0].is_common_share
    assert page.next_until == "2026-09-15"
    assert page.records[0].institution.breakdown is None
    assert page.records[0].foreigner.net_buy_volume == "-2"


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("get_stock_program_trades", "program-trades"),
        ("get_stock_short_selling", "short-selling"),
        ("get_stock_credit_trades", "credit-trades"),
        ("get_stock_securities_lending", "securities-lending"),
    ],
)
async def test_stock_trend_pages(httpx_mock: HTTPXMock, method: str, path: str) -> None:
    add_token_response(httpx_mock)
    add_api_response(
        httpx_mock,
        method="GET",
        url=f"{API}/stocks/005930/{path}?count=10&until=2026-09-01",
        result={"records": [], "nextUntil": None},
    )
    async with AsyncTossInvestClient("id", "secret") as client:
        page = await getattr(client.stocks, method)("005930", count=10, until="2026-09-01")
    assert page.records == []
    assert page.next_until is None


def add_stock_trend_page(httpx_mock: HTTPXMock, path: str, record: dict[str, object]) -> None:
    add_token_response(httpx_mock)
    add_api_response(
        httpx_mock,
        method="GET",
        url=f"{API}/stocks/005930/{path}?count=1",
        result={"records": [record], "nextUntil": "2026-07-15"},
    )


def test_program_trade_volumes(httpx_mock: HTTPXMock) -> None:
    add_stock_trend_page(
        httpx_mock,
        "program-trades",
        {
            "date": "2026-07-16",
            "arbitrage": {"buyVolume": "12", "sellVolume": "15", "netBuyVolume": "-3"},
            "nonArbitrage": {"buyVolume": "21", "sellVolume": "13", "netBuyVolume": "8"},
        },
    )
    with make_client() as client:
        page = client.stocks.get_stock_program_trades("005930", count=1)
    assert page.next_until == "2026-07-15"
    (record,) = page.records
    assert record.date == "2026-07-16"
    assert record.arbitrage.net_buy_volume == "-3"
    assert record.non_arbitrage.buy_volume == "21"
    assert record.non_arbitrage.sell_volume == "13"


def test_short_selling_rates(httpx_mock: HTTPXMock) -> None:
    add_stock_trend_page(
        httpx_mock,
        "short-selling",
        {
            "date": "2026-07-16",
            "updatedAt": "2026-07-16T17:25:43+09:00",
            "shortSellingVolume": "512300",
            "shortSellingAmount": "41250000000",
            "shortSellingVolumeRate": "0.03215",
            "shortSellingAmountRate": None,
        },
    )
    with make_client() as client:
        page = client.stocks.get_stock_short_selling("005930", count=1)
    assert page.next_until == "2026-07-15"
    (record,) = page.records
    assert record.short_selling_volume == "512300"
    assert record.short_selling_amount == "41250000000"
    assert record.short_selling_volume_rate == "0.03215"
    assert record.short_selling_amount_rate is None


def test_credit_trade_with_only_margin_loan(httpx_mock: HTTPXMock) -> None:
    add_stock_trend_page(
        httpx_mock,
        "credit-trades",
        {
            "date": "2026-07-16",
            "updatedAt": "2026-07-17T02:35:00+09:00",
            "marginLoan": {
                "newQuantity": "125300",
                "returnQuantity": "98200",
                "balanceQuantity": "2513400",
                "balanceRate": "0.0042",
                "tradingRate": "0.09",
            },
            "stockLoan": None,
        },
    )
    with make_client() as client:
        page = client.stocks.get_stock_credit_trades("005930", count=1)
    assert page.next_until == "2026-07-15"
    (record,) = page.records
    assert record.margin_loan is not None
    assert record.margin_loan.return_quantity == "98200"
    assert record.margin_loan.balance_rate == "0.0042"
    assert record.stock_loan is None


def test_securities_lending_balances(httpx_mock: HTTPXMock) -> None:
    add_stock_trend_page(
        httpx_mock,
        "securities-lending",
        {
            "date": "2026-07-16",
            "updatedAt": "2026-07-16T19:03:21+09:00",
            "executionQuantity": "210500",
            "repaymentQuantity": "185300",
            "balanceQuantity": "15234000",
            "balanceAmount": "1218720000000",
        },
    )
    with make_client() as client:
        page = client.stocks.get_stock_securities_lending("005930", count=1)
    assert page.next_until == "2026-07-15"
    (record,) = page.records
    assert record.updated_at == "2026-07-16T19:03:21+09:00"
    assert record.execution_quantity == "210500"
    assert record.repayment_quantity == "185300"
    assert record.balance_quantity == "15234000"
    assert record.balance_amount == "1218720000000"


def test_rankings_and_nullable_prices(httpx_mock: HTTPXMock) -> None:
    add_token_response(httpx_mock)
    stock = {
        "rank": 1,
        "symbol": "AAPL",
        "currency": "USD",
        "price": {"lastPrice": "125", "basePrice": "0", "changeRate": None},
        "tradingVolume": "100",
        "tradingAmount": "12500",
    }
    add_api_response(
        httpx_mock,
        method="GET",
        url=f"{API}/rankings?type=TOP_GAINERS&marketCountry=US&duration=1d"
        "&excludeInvestmentCaution=false&count=1",
        result={"rankings": [stock]},
    )
    empty = {"rankedAt": None, "netBuyRankings": [], "netSellRankings": []}
    add_api_response(
        httpx_mock,
        method="GET",
        url=f"{API}/rankings/investor-trading?count=5",
        result={"foreigner": empty, "institution": empty, "individual": empty},
    )
    with make_client() as client:
        page = client.rankings.get_rankings(
            ranking_type="TOP_GAINERS",
            market_country="US",
            duration="1d",
            exclude_investment_caution=False,
            count=1,
        )
        investors = client.rankings.get_investor_trading_rankings(count=5)
    assert page.rankings[0].price.change_rate is None
    assert investors.foreigner.net_buy_rankings == []


async def test_market_indicators(httpx_mock: HTTPXMock) -> None:
    add_token_response(httpx_mock)
    url = f"{API}/market-indicators"
    add_api_response(
        httpx_mock,
        method="GET",
        url=f"{url}/prices?symbols=KOSPI%2CKR_BOND_10Y",
        result=[{"symbol": "KOSPI", "lastPrice": "2500"}],
    )
    add_api_response(
        httpx_mock,
        method="GET",
        url=f"{url}/KOSPI/candles?interval=1m&count=1&before=2026-09-01T09%3A00%3A00%2B09%3A00",
        result={"candles": [], "nextBefore": None},
    )
    add_api_response(
        httpx_mock,
        method="GET",
        url=f"{url}/KOSDAQ/investor-trading?interval=1w&until=2026-09-01",
        result={"records": [], "nextUntil": "2026-08-25"},
    )
    async with AsyncTossInvestClient("id", "secret") as client:
        indicators = client.market_indicators
        prices = await indicators.get_prices(["KOSPI", "KR_BOND_10Y"])
        bars = await indicators.get_candles(
            "KOSPI", interval="1m", count=1, before="2026-09-01T09:00:00+09:00"
        )
        flows = await indicators.get_investor_trading("KOSDAQ", interval="1w", until="2026-09-01")
    assert prices[0].last_price == "2500"
    assert bars.next_before is None
    assert flows.next_until == "2026-08-25"


def test_sector_directory_and_members(httpx_mock: HTTPXMock) -> None:
    add_token_response(httpx_mock)
    sector = {"sectorId": "100", "name": "Chips", "depth": 1, "parentSectorId": None}
    details = {**sector, "summary": None, "performance": {"changeRates": []}}
    for suffix, result in [
        ("", {"sectors": [sector]}),
        ("/rankings?type=TOP_GAINERS&marketCountry=KR&duration=1w", {"rankings": []}),
        ("/100?marketCountry=KR", details),
        ("/100/stocks?marketCountry=KR", {"stocks": []}),
        ("/100/etfs?marketCountry=KR", {"etfs": []}),
    ]:
        add_api_response(httpx_mock, method="GET", url=f"{API}/sectors{suffix}", result=result)
    with make_client() as client:
        sectors = client.sectors
        sector_id = sectors.list_sectors().sectors[0].sector_id
        rankings = sectors.get_sector_rankings(
            ranking_type="TOP_GAINERS", market_country="KR", duration="1w"
        )
        detail = sectors.get_sector(sector_id, market_country="KR")
        assert not sectors.get_sector_stocks(sector_id, market_country="KR").stocks
        assert not sectors.get_sector_etfs(sector_id, market_country="KR").etfs
    assert not rankings.rankings
    assert detail.performance.change_rates == []
