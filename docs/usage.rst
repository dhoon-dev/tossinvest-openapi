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

Account-Scoped Operations
-------------------------

Account, asset, and order endpoints require the official
``X-Tossinvest-Account`` header. Configure a default account on the client or
pass ``account=...`` to an account-scoped method.

Order Safety
------------

Examples in this repository do not submit live orders by default. The order
example requires ``TOSSINVEST_ENABLE_LIVE_ORDER=true`` before it can submit a
request.

Order request models follow the official OpenAPI 1.1.5 shape. Provide exactly
one of ``quantity`` or ``orderAmount``; amount-based orders are US market-order
flows and must not include ``timeInForce``. Fractional ``quantity`` values are
accepted only for US market sell orders and can include at most six decimal
places; fractional buy orders should use ``orderAmount``. The official API
currently documents ``status=CLOSED`` order-list requests as returning
``400 closed-not-supported``.
