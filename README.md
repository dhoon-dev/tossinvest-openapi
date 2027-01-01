# tossinvest-openapi

Unofficial Python SDK for Toss Securities Open API. Both clients support all 43 REST operations in
[OpenAPI 1.2.32](https://openapi.tossinvest.com/openapi-docs/latest/openapi.json), including OAuth token issuance.

This project is not affiliated with, endorsed by, or maintained by Toss Securities. Verify all behavior against the
official API documentation before using this SDK in production.

Trading safety: this API can place real securities orders. Mistakes can cause financial loss. Test thoroughly with
small, controlled requests and review every order payload before enabling live order submission.

## Installation

SDK 1.4.0 and later require Python 3.13 or newer. If you use Python 3.12,
upgrade Python and recreate your virtual environment before updating the SDK.

```bash
uv add tossinvest-openapi
pip install tossinvest-openapi
```

## Configuration

The SDK does not read environment variables. Pass credentials explicitly when
constructing a client.

If your application uses environment variables, read them in your application code and pass the
values to `TossInvestClient` or `AsyncTossInvestClient`.

## Sync Quickstart

```python
import os

from tossinvest import TossInvestClient

with TossInvestClient(
    os.environ["TOSSINVEST_API_KEY"],
    os.environ["TOSSINVEST_SECRET_KEY"],
    account=os.getenv("TOSSINVEST_ACCOUNT"),
) as client:
    price = client.market_data.get_price(symbol="005930")
    print(price)
```

## Async Quickstart

```python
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
```

## Market Data

```python
import os

from tossinvest import TossInvestClient

with TossInvestClient(
    os.environ["TOSSINVEST_API_KEY"],
    os.environ["TOSSINVEST_SECRET_KEY"],
) as client:
    prices = client.market_data.get_prices(["005930", "000660"])
    candles = client.market_data.get_candles("005930", interval="1d", count=20)
```

The official OpenAPI spec defines market data lookup by `symbol` or `symbols`. It does not define a separate `market`
query parameter for price lookup.

## Accounts and Assets

```python
import os

from tossinvest import TossInvestClient

with TossInvestClient(
    os.environ["TOSSINVEST_API_KEY"],
    os.environ["TOSSINVEST_SECRET_KEY"],
    account=os.environ["TOSSINVEST_ACCOUNT"],
) as client:
    accounts = client.accounts.list_accounts()
    holdings = client.assets.get_holdings()
```

Use `client.accounts.list_accounts()` to discover an `accountSeq`. Holdings, transactions, and orders
require this value in the `X-Tossinvest-Account` header. Pass `account=...` when constructing the
client or per method call.

## Dry-Run Order Example

```python
import os

from tossinvest import OrderCreateRequest, TossInvestClient

request = OrderCreateRequest(
    clientOrderId="example-dry-run-001",
    symbol="005930",
    side="BUY",
    orderType="LIMIT",
    quantity="1",
    price="70000",
)

print(request.model_dump(by_alias=True, exclude_none=True))

# Submit only after your own review and external safeguards.
# with TossInvestClient(
#     os.environ["TOSSINVEST_API_KEY"],
#     os.environ["TOSSINVEST_SECRET_KEY"],
#     account=os.environ["TOSSINVEST_ACCOUNT"],
# ) as client:
#     response = client.orders.create_order(request)
```

The included `examples/place_order_dry_run.py` exits before submitting unless
`TOSSINVEST_ENABLE_LIVE_ORDER=true` is set.

Provide exactly one of `quantity` or `orderAmount`. Amount-based orders require a US market order
without `timeInForce`. Fractional quantities are allowed only for US market sells, with up to six
decimal places. Use `orderAmount` for fractional buys. Korean opening auction orders accept
`timeInForce="OPG"` with `LIMIT` or `MARKET`. Use `client.orders.list_orders(status="CLOSED")` to
retrieve paginated order history.

Conditional orders can trigger real trades. Modifying one replaces its ID. Canceling a condition
leaves any order it already triggered in place. See [usage](docs/usage.rst) for read-only examples.

## Error Handling

```python
import os

from tossinvest import TossInvestAPIError, TossInvestClient, TossInvestRateLimitError

try:
    with TossInvestClient(
        os.environ["TOSSINVEST_API_KEY"],
        os.environ["TOSSINVEST_SECRET_KEY"],
        account=os.environ["TOSSINVEST_ACCOUNT"],
    ) as client:
        client.orders.get_buying_power(currency="KRW")
except TossInvestRateLimitError as exc:
    print(f"Rate limited. Retry after: {exc.retry_after}")
except TossInvestAPIError as exc:
    print(f"API error: status={exc.status_code} code={exc.api_code} request_id={exc.request_id}")
```

Exception strings are sanitized and do not include credentials, authorization headers, or client secrets. Raw API error
metadata is available on exception attributes such as `status_code`, `response_body`, `request_id`, `trace_id`,
`retry_after`, `endpoint`, and `api_code`.

## Public API

- `TossInvestClient`
- `AsyncTossInvestClient`
- `TossInvestConfig`
- `OAuth2TokenProvider`
- `client.market_data`
- `client.stocks`
- `client.market_info`
- `client.market_indicators`
- `client.rankings`
- `client.sectors`
- `client.accounts`
- `client.assets`
- `client.transactions`
- `client.orders`
- `client.conditional_orders`

## Updating the OpenAPI Spec

The raw OpenAPI JSON is ignored by git because it contains upstream documentation text. Fetch it locally when needed:

```bash
uv run python scripts/fetch_openapi.py
uv run python scripts/inspect_openapi.py
```

The SDK implementation should follow the official OpenAPI JSON when documentation sources disagree.

## Development

Use a version of uv that provides `uv audit`. The audit checks the locked
dependencies against the OSV database and requires network access.

```bash
uv audit --locked
uv sync --locked --all-extras --group docs
uv run --locked ruff format --check .
uv run --locked ruff check .
uv run --locked ty check
uv run --locked pytest -m "not live"
uv run --locked --group docs sphinx-build -W -b html docs docs/_build/html
uv build
```

Normal unit tests use mocked HTTP and do not require network access.

Read-only live tests are opt-in and may load local credentials from `.env`.
The SDK itself does not read `.env`; only the live test helper does.

```bash
cp .env.example .env
# Edit .env with TOSSINVEST_API_KEY and TOSSINVEST_SECRET_KEY.
uv run pytest -m live
```

Live tests run only when `TOSSINVEST_ENABLE_LIVE_TESTS=true` is set in `.env`
or the shell environment. Account-scoped live tests call `/api/v1/accounts` and
use the first returned `accountSeq` by default. Set optional `TOSSINVEST_ACCOUNT`
only when you want to force a specific account sequence. It is not an email
address. Live order tests must require the separate
`TOSSINVEST_ENABLE_LIVE_ORDER=true` flag.

## Continuous Integration

The GitHub Actions workflow in `.github/workflows/ci.yml` runs formatting, linting,
type checking, mocked unit tests, documentation builds, and package builds on
Python 3.13, 3.14, and 3.15. CI audits the lockfile once per workflow run.
Tag pushes also verify that the tag version matches `pyproject.toml`,
`uv.lock`, `src/tossinvest/_version.py`, and `docs/conf.py`.

Pushing a `v*` tag also starts `.github/workflows/release.yml`. The release
workflow checks out that tag, repeats the local quality gate, builds the package,
archives the Sphinx HTML output, and creates a draft GitHub Release with the
package and documentation artifacts attached. Maintainers can also run the
`Release` workflow manually with an existing tag such as `v1.0.0` when they need
to intentionally publish a non-draft or prerelease release. Published non-draft,
non-prerelease manual runs deploy the Sphinx HTML output to GitHub Pages as the
latest documentation site.

Before running a published release for the first time, enable GitHub Pages in the
repository settings and set **Build and deployment** > **Source** to **GitHub
Actions**. Draft and prerelease runs skip the Pages deployment path. The release
workflow assumes Pages is already enabled; `actions/configure-pages` can only
enable Pages automatically when it is given a token other than the default
`GITHUB_TOKEN` with Pages administration permissions.

Read-only live tests do not run in CI because the `live` job currently fails on
GitHub-hosted runners. The job is kept disabled in `.github/workflows/ci.yml`
so it is skipped for pushes, pull requests, and manual `workflow_dispatch` runs.

Configure these repository secrets before re-enabling live CI:

- `TOSSINVEST_API_KEY`
- `TOSSINVEST_SECRET_KEY`

Optional repository settings:

- `TOSSINVEST_ACCOUNT` as a repository secret, when you want to force a specific
  account sequence.
- `TOSSINVEST_BASE_URL`, `TOSSINVEST_LIVE_SYMBOL`, and
  `TOSSINVEST_LIVE_CURRENCY` as repository variables, when the defaults should
  be overridden.

Local workflow checks can be run with `act`:

```bash
act push -j quality -W .github/workflows/ci.yml
```
