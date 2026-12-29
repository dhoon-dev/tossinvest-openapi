from __future__ import annotations

import json

import pytest
from pydantic import ValidationError
from pytest_httpx import HTTPXMock

from tossinvest import (
    AsyncTossInvestClient,
    ConditionalOrderCreateRequest,
    ConditionalOrderModifyRequest,
    TossInvestValidationError,
)

from .conftest import BASE_URL, add_api_response, add_token_response, make_client

URL = f"{BASE_URL}/api/v1/conditional-orders"


def paired_terms() -> dict[str, object]:
    return {
        "type": "OCO",
        "quantity": "2",
        "orderType": "LIMIT",
        "expireDate": "2027-01-20",
        "first": {"orderSide": "SELL", "triggerPrice": "110", "orderPrice": "109"},
        "second": {"orderSide": "SELL", "triggerPrice": "90", "orderPrice": "89"},
    }


def test_conditional_order_lifecycle(httpx_mock: HTTPXMock) -> None:
    add_token_response(httpx_mock)
    add_api_response(
        httpx_mock,
        method="POST",
        url=URL,
        result={"conditionalOrderId": "original", "clientOrderId": "entry-1"},
    )
    add_api_response(
        httpx_mock,
        method="POST",
        url=f"{URL}/original/modify",
        result={"conditionalOrderId": "replacement"},
    )
    httpx_mock.add_response(method="DELETE", url=f"{URL}/replacement", status_code=204)
    payload = {**paired_terms(), "symbol": "AAPL", "clientOrderId": "entry-1"}
    changes = {
        "type": "SINGLE",
        "quantity": "1",
        "orderType": "MARKET",
        "expireDate": "2027-01-21",
        "first": {"orderSide": "SELL", "triggerPrice": "85"},
    }

    with make_client(account=1) as client:
        orders = client.conditional_orders
        created = orders.create_conditional_order(
            ConditionalOrderCreateRequest.model_validate(payload), account=2
        )
        modified = orders.modify_conditional_order(
            created.conditional_order_id,
            ConditionalOrderModifyRequest.model_validate(changes),
            account=2,
        )
        orders.cancel_conditional_order(modified.conditional_order_id, account=2)

    _, create, modify, cancel = httpx_mock.get_requests()
    assert created.client_order_id == "entry-1"
    assert modified.conditional_order_id == "replacement"
    assert json.loads(create.content) == payload
    assert json.loads(modify.content) == changes
    assert cancel.content == b""
    for request in (create, modify, cancel):
        assert request.headers["x-tossinvest-account"] == "2"


async def test_conditional_order_history(httpx_mock: HTTPXMock) -> None:
    add_token_response(httpx_mock)
    item = {
        "conditionalOrderId": "first-id",
        "type": "SINGLE",
        "status": "WATCHING",
        "symbol": "AAPL",
        "market": "US",
        "quantity": "1",
        "orderType": "MARKET",
        "first": {"type": "STOP", "status": "WATCHING", "orderSide": "BUY", "triggerPrice": "90"},
        "createdAt": "2026-12-18T15:00:00+09:00",
    }
    add_api_response(
        httpx_mock,
        method="GET",
        url=f"{URL}?status=OPEN&symbol=AAPL&cursor=previous&limit=1",
        result={"conditionalOrders": [item], "hasNext": True, "nextCursor": "more"},
    )
    add_api_response(httpx_mock, method="GET", url=f"{URL}/first-id", result=item)
    async with AsyncTossInvestClient("id", "secret", account=4) as client:
        orders = client.conditional_orders
        page = await orders.list_conditional_orders(
            status="OPEN", symbol="AAPL", cursor="previous", limit=1
        )
        order = await orders.get_conditional_order(page.conditional_orders[0].conditional_order_id)

    assert order == page.conditional_orders[0]
    assert order.first.trigger_price == "90"
    assert order.second is None
    assert page.has_next
    assert page.next_cursor == "more"
    requests = httpx_mock.get_requests(method="GET")
    assert all(r.headers["x-tossinvest-account"] == "4" for r in requests)


def test_conditional_order_requires_account_and_id(httpx_mock: HTTPXMock) -> None:
    with make_client() as client:
        with pytest.raises(TossInvestValidationError, match="requires an account"):
            client.conditional_orders.cancel_conditional_order("example")
        with pytest.raises(TossInvestValidationError, match="must not be empty"):
            client.conditional_orders.get_conditional_order("", account=2)
    assert not httpx_mock.get_requests()


@pytest.mark.parametrize(
    "changes",
    [
        {"type": "SINGLE"},
        {"type": "OTO"},
        {"second": None},
        {"orderType": "MARKET"},
        {"first": {"orderSide": "SELL", "triggerPrice": "110"}},
        {"second": {"orderSide": "SELL", "triggerPrice": "120", "orderPrice": "119"}},
        {"second": {"orderSide": "BUY", "triggerPrice": "90", "orderPrice": "89"}},
        {"type": "SINGLE", "orderType": "MARKET", "second": None},
        {"quantity": "-1"},
        {"expireDate": "2027-02-29"},
        {"expireDate": "2028-04-31"},
        {"expireDate": "2028-13-01"},
        {"expireDate": "20280229"},
    ],
)
def test_invalid_conditional_orders(changes: dict[str, object]) -> None:
    terms = {**paired_terms(), **changes}
    with pytest.raises(ValidationError):
        ConditionalOrderModifyRequest.model_validate(terms)
    with pytest.raises(ValidationError):
        ConditionalOrderCreateRequest.model_validate({**terms, "symbol": "AAPL"})


def test_conditional_order_preserves_leap_day() -> None:
    terms = {**paired_terms(), "expireDate": "2028-02-29"}
    create = ConditionalOrderCreateRequest.model_validate({**terms, "symbol": "AAPL"})
    modify = ConditionalOrderModifyRequest.model_validate(terms)
    for request in (create, modify):
        assert request.expire_date == "2028-02-29"
        assert request.model_dump(by_alias=True)["expireDate"] == "2028-02-29"


def test_oto_buys_before_selling() -> None:
    terms = paired_terms()
    terms["type"] = "OTO"
    terms["first"] = {"orderSide": "BUY", "triggerPrice": "80", "orderPrice": "81"}
    request = ConditionalOrderModifyRequest.model_validate(terms)
    assert request.first.order_side == "BUY"
    assert request.second is not None
    assert request.second.order_side == "SELL"
