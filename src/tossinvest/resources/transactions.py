"""Transaction resource methods."""

from __future__ import annotations

from collections.abc import Sequence

from tossinvest._http import AsyncHTTPClient, SyncHTTPClient
from tossinvest.models import PaginatedTransactionResponse, TransactionType, parse_model


class TransactionsResource:
    """Synchronous transaction endpoints."""

    def __init__(self, http: SyncHTTPClient) -> None:
        self._http = http

    def get_transactions(
        self,
        *,
        transaction_types: Sequence[TransactionType] | None = None,
        from_date: str | None = None,
        to_date: str | None = None,
        cursor: str | None = None,
        limit: int | None = None,
        account: str | int | None = None,
    ) -> PaginatedTransactionResponse:
        """Return account transactions filtered by settlement date.

        Dates are inclusive in KST. Pass a sequence of transaction types to match any
        of them. Reuse ``next_cursor`` with the same filters and account. Pass
        ``account`` to override the default account sequence.

        Rate limit group: ``TRANSACTION``. On ``429``, respect
        ``Retry-After`` or ``X-RateLimit-Reset`` before retrying.
        """
        result = self._http.request(
            "GET",
            "/api/v1/transactions",
            params={
                "transactionTypes": transaction_types,
                "from": from_date,
                "to": to_date,
                "cursor": cursor,
                "limit": limit,
            },
            account_required=True,
            account=account,
        )
        return parse_model(PaginatedTransactionResponse, result)


class AsyncTransactionsResource:
    """Asynchronous transaction endpoints."""

    def __init__(self, http: AsyncHTTPClient) -> None:
        self._http = http

    async def get_transactions(
        self,
        *,
        transaction_types: Sequence[TransactionType] | None = None,
        from_date: str | None = None,
        to_date: str | None = None,
        cursor: str | None = None,
        limit: int | None = None,
        account: str | int | None = None,
    ) -> PaginatedTransactionResponse:
        """Return account transactions filtered by settlement date.

        Dates are inclusive in KST. Pass a sequence of transaction types to match any
        of them. Reuse ``next_cursor`` with the same filters and account. Pass
        ``account`` to override the default account sequence.

        Rate limit group: ``TRANSACTION``. On ``429``, respect
        ``Retry-After`` or ``X-RateLimit-Reset`` before retrying.
        """
        result = await self._http.request(
            "GET",
            "/api/v1/transactions",
            params={
                "transactionTypes": transaction_types,
                "from": from_date,
                "to": to_date,
                "cursor": cursor,
                "limit": limit,
            },
            account_required=True,
            account=account,
        )
        return parse_model(PaginatedTransactionResponse, result)
