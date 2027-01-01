# Changelog

## 1.4.0

- Require Python 3.13 or newer and test Python 3.13, 3.14, and 3.15 in CI.
- Require patched versions of AnyIO and certifi for SDK installations.
- Upgrade Sphinx, Docutils, and urllib3 for documentation builds.
- Audit locked dependencies in CI and before building a release.

## 1.3.0

- Support TossInvest REST OpenAPI 1.2.32 in both clients, including stock listings,
  trading trends, rankings, indicators, sectors, transactions, and conditional orders.
- Support Korean opening auction orders and document closed-order pagination.
- Accept stock records without an English name as shown in the ETF example.

## 1.0.1

- Fixed MCP account lookup caching to avoid duplicate `list_accounts` calls
  within the TossInvest `ACCOUNT` rate-limit window.
- Updated retry handling to honor TossInvest rate-limit retry headers.

## 0.1.0

- Initial unofficial SDK scaffold for Toss Securities Open API.
- Added synchronous and asynchronous clients.
- Added OAuth 2.0 client-credentials token handling with in-memory caching.
- Added market data, stock, market info, account, asset, and order resources.
- Added network-free unit tests and safe examples.
