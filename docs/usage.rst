Usage
=====

Configuration
-------------

The SDK does not read environment variables. Pass credentials explicitly when
constructing a client.

If your application uses environment variables, read them in application code
and pass those values to ``TossInvestClient`` or ``AsyncTossInvestClient``.

Synchronous Client
------------------

.. code-block:: python

   import os

   from tossinvest import TossInvestClient

   with TossInvestClient(
       os.environ["TOSSINVEST_API_KEY"],
       os.environ["TOSSINVEST_SECRET_KEY"],
       account=os.getenv("TOSSINVEST_ACCOUNT"),
   ) as client:
       price = client.market_data.get_price(symbol="005930")
       print(price)

Asynchronous Client
-------------------

.. code-block:: python

   import asyncio
   import os

   from tossinvest import AsyncTossInvestClient


   async def main() -> None:
       async with AsyncTossInvestClient(
           os.environ["TOSSINVEST_API_KEY"],
           os.environ["TOSSINVEST_SECRET_KEY"],
           account=os.getenv("TOSSINVEST_ACCOUNT"),
       ) as client:
           price = await client.market_data.get_price(symbol="005930")
           print(price)


   asyncio.run(main())

OpenAPI Version Metadata
------------------------

Use ``SUPPORTED_OPENAPI_VERSION`` for the official OpenAPI version modeled by
this SDK release. Use ``get_latest_openapi_version()`` to fetch the current
official ``/openapi-docs/latest/openapi.json`` version without OAuth.

.. code-block:: python

   from tossinvest import SUPPORTED_OPENAPI_VERSION, TossInvestClient

   with TossInvestClient("client-id", "client-secret") as client:
       supported = client.get_supported_openapi_version()
       latest = client.get_latest_openapi_version()

   assert supported == SUPPORTED_OPENAPI_VERSION
   print(latest)

Market Research
---------------

The following read-only calls use an existing synchronous client. For the
asynchronous client, await each method. OpenAPI 1.2.32 covers REST operations.
Real-time WebSocket subscriptions are defined separately in AsyncAPI.

.. code-block:: python

   stocks = client.stocks.list_stocks(market="KOSPI", common_share=True)
   flows = client.stocks.get_stock_investor_trading("005930", count=10)
   if flows.next_until:
       older = client.stocks.get_stock_investor_trading("005930", until=flows.next_until)

   gains = client.rankings.get_rankings(
       ranking_type="TOP_GAINERS", market_country="US", duration="1d", count=10
   )
   quotes = client.market_indicators.get_prices(["KOSPI", "KR_BOND_10Y"])
   bars = client.market_indicators.get_candles("KOSDAQ", interval="1m")
   sectors = client.sectors.list_sectors()
   if sectors.sectors:
       members = client.sectors.get_sector_stocks(sectors.sectors[0].sector_id, market_country="KR")

Stock investor trading reports share volumes. Market indicator investor
trading reports amounts in KRW. A provisional daily record can omit individual
or institutional details. For candles, pass ``next_before`` unchanged as
``before`` to request the next page.

Account-Scoped Operations
-------------------------

Choose an ``accountSeq`` from ``client.accounts.list_accounts()``. Holdings,
transactions, and order endpoints require this value in the
``X-Tossinvest-Account`` header. Configure a default account on the client or
pass ``account=...`` to an account-scoped method.

.. code-block:: python

   page = client.transactions.get_transactions(
       transaction_types=["BUY", "SELL"], from_date="2026-09-01", limit=20
   )
   history = client.orders.list_orders(status="CLOSED", limit=20)
   active = client.conditional_orders.list_conditional_orders(status="OPEN")

Transaction date filters use settlement dates in KST. Order history uses order
creation dates in KST. For paginated results, check ``has_next`` and pass
``next_cursor`` as ``cursor`` with the same filters and account. Ordinary
``OPEN`` orders are returned in a single response.

Order Safety
------------

Examples in this repository do not submit live orders by default. The order
example requires ``TOSSINVEST_ENABLE_LIVE_ORDER=true`` before it can submit a
request.

Provide exactly one of ``quantity`` or ``orderAmount``. Amount-based orders
require a US market order without ``timeInForce``. Fractional quantities
are supported only for US market sells with at most six decimal places.
Use ``orderAmount`` for fractional buys. Korean opening auction orders use
``timeInForce="OPG"`` with either ``LIMIT`` or ``MARKET``. US closing auction
orders use ``CLS`` with ``LIMIT``.

Conditional Orders
------------------

Constructing a request does not submit it. The following example only
serializes a single trigger.

.. code-block:: python

   from tossinvest import ConditionalOrderCreateRequest, ConditionRequest

   request = ConditionalOrderCreateRequest(
       symbol="005930",
       type="SINGLE",
       quantity="1",
       orderType="LIMIT",
       expireDate="2027-01-20",
       first=ConditionRequest(orderSide="SELL", triggerPrice="80000", orderPrice="80000"),
   )
   payload = request.model_dump(by_alias=True, exclude_none=True)

Each limit condition requires an order price. Market conditions omit it.
OCO requires two limit sells with the current price between the higher first
trigger and the lower second trigger. OTO requires a limit buy followed by a
limit sell. The server checks current prices, trading sessions, and expiry.

Modifying a conditional order replaces all conditions and issues a new
``conditional_order_id``. Use that ID for subsequent calls. Cancellation
returns ``None`` on HTTP 204. Any order already submitted by the trigger remains active.
