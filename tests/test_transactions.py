from __future__ import annotations

import pytest
from pytest_httpx import HTTPXMock

from tossinvest import AsyncTossInvestClient, TossInvestValidationError

from .conftest import BASE_URL, add_api_response, add_token_response, make_client


async def test_transaction_filters_and_account_override(httpx_mock: HTTPXMock) -> None:
    add_token_response(httpx_mock)
    deposit = {
        "transactionType": "DEPOSIT",
        "marketCountry": "KR",
        "currency": "KRW",
        "symbol": None,
        "assetClass": None,
        "isinCode": None,
        "quantity": None,
        "filledPrice": None,
        "amount": "1000",
        "commission": "0",
        "tax": "0",
        "netAmount": "1000",
        "exchangeRate": None,
        "settlementDate": "2026-09-03",
        "settled": True,
        "transactionTime": None,
        "isCancellation": False,
    }
    add_api_response(
        httpx_mock,
        method="GET",
        url=f"{BASE_URL}/api/v1/transactions?transactionTypes=BUY%2CDEPOSIT"
        "&from=2026-09-01&to=2026-09-30&cursor=first&limit=20",
        result={"transactions": [deposit], "nextCursor": "next", "hasNext": True},
    )
    async with AsyncTossInvestClient("id", "secret", account=1) as client:
        page = await client.transactions.get_transactions(
            transaction_types=["BUY", "DEPOSIT"],
            from_date="2026-09-01",
            to_date="2026-09-30",
            cursor="first",
            limit=20,
            account=2,
        )
    assert httpx_mock.get_requests(method="GET")[0].headers["x-tossinvest-account"] == "2"
    assert page.has_next
    assert page.next_cursor == "next"
    assert page.transactions[0].net_amount == "1000"
    assert page.transactions[0].asset_class is None


def test_transactions_require_account(httpx_mock: HTTPXMock) -> None:
    with make_client() as client, pytest.raises(TossInvestValidationError, match="requires"):
        client.transactions.get_transactions()
    assert not httpx_mock.get_requests()
