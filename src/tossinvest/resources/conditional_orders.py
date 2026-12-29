"""Conditional order resource methods."""

from __future__ import annotations

from tossinvest._http import AsyncHTTPClient, SyncHTTPClient
from tossinvest.models import (
    ConditionalOrderCreateRequest,
    ConditionalOrderCreateResponse,
    ConditionalOrderDetailResponse,
    ConditionalOrderModifyRequest,
    ConditionalOrderResponse,
    OrderListStatus,
    PaginatedConditionalOrderResponse,
    parse_model,
)

from ._utils import path_segment


class ConditionalOrdersResource:
    """Synchronous conditional order endpoints."""

    def __init__(self, http: SyncHTTPClient) -> None:
        self._http = http

    def create_conditional_order(
        self, request: ConditionalOrderCreateRequest, *, account: str | int | None = None
    ) -> ConditionalOrderCreateResponse:
        """Register a live conditional order that can trigger real trades.

        Check all trigger prices, expiry, and order terms before submitting. Pass
        ``account`` to override the default account sequence.

        Rate limit group: ``CONDITIONAL_ORDER``. On ``429``, respect
        ``Retry-After`` or ``X-RateLimit-Reset`` before retrying.
        """
        result = self._http.request(
            "POST",
            "/api/v1/conditional-orders",
            json=request,
            account_required=True,
            account=account,
        )
        return parse_model(ConditionalOrderCreateResponse, result)

    def list_conditional_orders(
        self,
        *,
        status: OrderListStatus,
        symbol: str | None = None,
        cursor: str | None = None,
        limit: int | None = None,
        account: str | int | None = None,
    ) -> PaginatedConditionalOrderResponse:
        """List open or closed conditional orders for an account.

        Pass ``next_cursor`` as ``cursor`` to fetch another page. Pass ``account`` to
        override the default account sequence.

        Rate limit group: ``CONDITIONAL_ORDER_HISTORY``. On ``429``, respect
        ``Retry-After`` or ``X-RateLimit-Reset`` before retrying.
        """
        result = self._http.request(
            "GET",
            "/api/v1/conditional-orders",
            params={"status": status, "symbol": symbol, "cursor": cursor, "limit": limit},
            account_required=True,
            account=account,
        )
        return parse_model(PaginatedConditionalOrderResponse, result)

    def get_conditional_order(
        self, conditional_order_id: str, *, account: str | int | None = None
    ) -> ConditionalOrderDetailResponse:
        """Return the current state of a conditional order and its legs.

        Pass ``account`` to override the default account sequence.

        Rate limit group: ``CONDITIONAL_ORDER_HISTORY``. On ``429``, respect
        ``Retry-After`` or ``X-RateLimit-Reset`` before retrying.
        """
        conditional_order_id = path_segment("conditional_order_id", conditional_order_id)
        result = self._http.request(
            "GET",
            f"/api/v1/conditional-orders/{conditional_order_id}",
            account_required=True,
            account=account,
        )
        return parse_model(ConditionalOrderDetailResponse, result)

    def modify_conditional_order(
        self,
        conditional_order_id: str,
        request: ConditionalOrderModifyRequest,
        *,
        account: str | int | None = None,
    ) -> ConditionalOrderResponse:
        """Replace a live conditional order and return its new identifier.

        Supply every condition to keep. Use the returned ID for all later calls
        because the original ID becomes invalid. Pass ``account`` to override the
        default account sequence.

        Rate limit group: ``CONDITIONAL_ORDER``. On ``429``, respect
        ``Retry-After`` or ``X-RateLimit-Reset`` before retrying.
        """
        conditional_order_id = path_segment("conditional_order_id", conditional_order_id)
        result = self._http.request(
            "POST",
            f"/api/v1/conditional-orders/{conditional_order_id}/modify",
            json=request,
            account_required=True,
            account=account,
        )
        return parse_model(ConditionalOrderResponse, result)

    def cancel_conditional_order(
        self, conditional_order_id: str, *, account: str | int | None = None
    ) -> None:
        """Cancel a live conditional order and return None on HTTP 204.

        An order already submitted by a trigger remains active. Pass ``account`` to
        override the default account sequence.

        Rate limit group: ``CONDITIONAL_ORDER``. On ``429``, respect
        ``Retry-After`` or ``X-RateLimit-Reset`` before retrying.
        """
        conditional_order_id = path_segment("conditional_order_id", conditional_order_id)
        self._http.request(
            "DELETE",
            f"/api/v1/conditional-orders/{conditional_order_id}",
            account_required=True,
            account=account,
        )


class AsyncConditionalOrdersResource:
    """Asynchronous conditional order endpoints."""

    def __init__(self, http: AsyncHTTPClient) -> None:
        self._http = http

    async def create_conditional_order(
        self, request: ConditionalOrderCreateRequest, *, account: str | int | None = None
    ) -> ConditionalOrderCreateResponse:
        """Register a live conditional order that can trigger real trades.

        Check all trigger prices, expiry, and order terms before submitting. Pass
        ``account`` to override the default account sequence.

        Rate limit group: ``CONDITIONAL_ORDER``. On ``429``, respect
        ``Retry-After`` or ``X-RateLimit-Reset`` before retrying.
        """
        result = await self._http.request(
            "POST",
            "/api/v1/conditional-orders",
            json=request,
            account_required=True,
            account=account,
        )
        return parse_model(ConditionalOrderCreateResponse, result)

    async def list_conditional_orders(
        self,
        *,
        status: OrderListStatus,
        symbol: str | None = None,
        cursor: str | None = None,
        limit: int | None = None,
        account: str | int | None = None,
    ) -> PaginatedConditionalOrderResponse:
        """List open or closed conditional orders for an account.

        Pass ``next_cursor`` as ``cursor`` to fetch another page. Pass ``account`` to
        override the default account sequence.

        Rate limit group: ``CONDITIONAL_ORDER_HISTORY``. On ``429``, respect
        ``Retry-After`` or ``X-RateLimit-Reset`` before retrying.
        """
        result = await self._http.request(
            "GET",
            "/api/v1/conditional-orders",
            params={"status": status, "symbol": symbol, "cursor": cursor, "limit": limit},
            account_required=True,
            account=account,
        )
        return parse_model(PaginatedConditionalOrderResponse, result)

    async def get_conditional_order(
        self, conditional_order_id: str, *, account: str | int | None = None
    ) -> ConditionalOrderDetailResponse:
        """Return the current state of a conditional order and its legs.

        Pass ``account`` to override the default account sequence.

        Rate limit group: ``CONDITIONAL_ORDER_HISTORY``. On ``429``, respect
        ``Retry-After`` or ``X-RateLimit-Reset`` before retrying.
        """
        conditional_order_id = path_segment("conditional_order_id", conditional_order_id)
        result = await self._http.request(
            "GET",
            f"/api/v1/conditional-orders/{conditional_order_id}",
            account_required=True,
            account=account,
        )
        return parse_model(ConditionalOrderDetailResponse, result)

    async def modify_conditional_order(
        self,
        conditional_order_id: str,
        request: ConditionalOrderModifyRequest,
        *,
        account: str | int | None = None,
    ) -> ConditionalOrderResponse:
        """Replace a live conditional order and return its new identifier.

        Supply every condition to keep. Use the returned ID for all later calls
        because the original ID becomes invalid. Pass ``account`` to override the
        default account sequence.

        Rate limit group: ``CONDITIONAL_ORDER``. On ``429``, respect
        ``Retry-After`` or ``X-RateLimit-Reset`` before retrying.
        """
        conditional_order_id = path_segment("conditional_order_id", conditional_order_id)
        result = await self._http.request(
            "POST",
            f"/api/v1/conditional-orders/{conditional_order_id}/modify",
            json=request,
            account_required=True,
            account=account,
        )
        return parse_model(ConditionalOrderResponse, result)

    async def cancel_conditional_order(
        self, conditional_order_id: str, *, account: str | int | None = None
    ) -> None:
        """Cancel a live conditional order and return None on HTTP 204.

        An order already submitted by a trigger remains active. Pass ``account`` to
        override the default account sequence.

        Rate limit group: ``CONDITIONAL_ORDER``. On ``429``, respect
        ``Retry-After`` or ``X-RateLimit-Reset`` before retrying.
        """
        conditional_order_id = path_segment("conditional_order_id", conditional_order_id)
        await self._http.request(
            "DELETE",
            f"/api/v1/conditional-orders/{conditional_order_id}",
            account_required=True,
            account=account,
        )
