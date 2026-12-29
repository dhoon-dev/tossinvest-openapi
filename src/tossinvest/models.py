"""Pydantic models for TossInvest requests and API result payloads."""

from __future__ import annotations

import re
from datetime import date
from decimal import Decimal
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

type CandleInterval = Literal["1m", "1d"]
type CurrencyCode = Literal["KRW", "USD"]
type OrderListStatus = Literal["OPEN", "CLOSED"]
type OrderSide = Literal["BUY", "SELL"]
type OrderTimeInForce = Literal["DAY", "CLS", "OPG"]
type OrderType = Literal["LIMIT", "MARKET"]

type ConditionalOrderType = Literal["SINGLE", "OCO", "OTO"]
type InvestorTradingInterval = Literal["1d", "1w", "1mo", "1y"]
type MarketCountry = Literal["KR", "US"]
type RankingDuration = Literal["realtime", "1d", "1w", "1mo", "3mo", "6mo", "1y"]
type RankingType = Literal[
    "MARKET_TRADING_AMOUNT",
    "MARKET_TRADING_VOLUME",
    "TOP_GAINERS",
    "TOP_LOSERS",
    "TOSS_SECURITIES_TRADING_AMOUNT",
    "TOSS_SECURITIES_TRADING_VOLUME",
]
type SectorRankingDuration = Literal["1d", "1w", "1mo", "3mo", "6mo", "1y"]
type SectorRankingType = Literal["TOP_GAINERS", "MARKET_TRADING_AMOUNT"]
type SecurityType = Literal[
    "STOCK",
    "FOREIGN_STOCK",
    "DEPOSITARY_RECEIPT",
    "INFRASTRUCTURE_FUND",
    "REIT",
    "ETF",
    "FOREIGN_ETF",
    "ETN",
    "STOCK_WARRANTS",
]
type StockMarket = Literal["KOSPI", "KOSDAQ", "NYSE", "NASDAQ", "AMEX", "KR_ETC", "US_ETC"]
type StockStatus = Literal["SCHEDULED", "ACTIVE", "DELISTED"]
type TransactionType = Literal[
    "BUY",
    "SELL",
    "SECURITIES_TRANSFER_IN",
    "SECURITIES_TRANSFER_OUT",
    "DEPOSIT",
    "WITHDRAWAL",
    "EXCHANGE_IN",
    "EXCHANGE_OUT",
    "DIVIDEND",
    "INTEREST",
    "FEE",
]

_KRX_SYMBOL_PATTERN = re.compile(r"^(?=.*[0-9])[A-Za-z0-9]{6}$")


class TossInvestModel(BaseModel):
    """Base model that preserves additive API fields and official aliases."""

    model_config = ConfigDict(extra="allow", populate_by_name=True)


class TossInvestRequestModel(BaseModel):
    """Base model that rejects unsupported request fields."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True)


class ApiError(TossInvestModel):
    """Error object from the official API error envelope."""

    request_id: str = Field(alias="requestId")
    code: str
    message: str
    data: dict[str, object] | None = None


class OAuth2TokenResponse(TossInvestModel):
    """OAuth token endpoint response."""

    access_token: str
    token_type: Literal["Bearer"]
    expires_in: int


class OrderbookEntry(TossInvestModel):
    """Single bid or ask level in an orderbook."""

    price: str
    volume: str


class OrderbookResponse(TossInvestModel):
    """Orderbook result for a requested symbol."""

    currency: str
    asks: list[OrderbookEntry]
    bids: list[OrderbookEntry]
    timestamp: str | None = None


class PriceResponse(TossInvestModel):
    """Current price result for a symbol."""

    symbol: str
    last_price: str = Field(alias="lastPrice")
    currency: str
    timestamp: str | None = None


class Trade(TossInvestModel):
    """Recent trade execution result for a symbol."""

    price: str
    volume: str
    timestamp: str
    currency: str


class PriceLimitResponse(TossInvestModel):
    """Upper and lower price limit result for a symbol."""

    timestamp: str
    currency: str
    lower_limit_price: str | None = Field(default=None, alias="lowerLimitPrice")
    upper_limit_price: str | None = Field(default=None, alias="upperLimitPrice")


class Candle(TossInvestModel):
    """OHLCV candle item."""

    timestamp: str
    open_price: str = Field(alias="openPrice")
    high_price: str = Field(alias="highPrice")
    low_price: str = Field(alias="lowPrice")
    close_price: str = Field(alias="closePrice")
    volume: str
    currency: str


class CandlePageResponse(TossInvestModel):
    """Cursor-like candle page with the next upper-bound timestamp."""

    candles: list[Candle]
    next_before: str | None = Field(default=None, alias="nextBefore")


class KrMarketDetail(TossInvestModel):
    """Additional Korean market flags returned with stock information."""

    liquidation_trading: bool = Field(alias="liquidationTrading")
    nxt_supported: bool = Field(alias="nxtSupported")
    krx_trading_suspended: bool = Field(alias="krxTradingSuspended")
    nxt_trading_suspended: bool | None = Field(default=None, alias="nxtTradingSuspended")


class StockInfo(TossInvestModel):
    """Stock master data returned by the stock information endpoint."""

    symbol: str
    name: str
    # The official ETF example omits this otherwise required field.
    english_name: str | None = Field(default=None, alias="englishName")
    isin_code: str = Field(alias="isinCode")
    market: str
    security_type: str = Field(alias="securityType")
    is_common_share: bool = Field(alias="isCommonShare")
    status: str
    currency: str
    shares_outstanding: str = Field(alias="sharesOutstanding")
    list_date: str | None = Field(default=None, alias="listDate")
    delist_date: str | None = Field(default=None, alias="delistDate")
    leverage_factor: str | None = Field(default=None, alias="leverageFactor")
    korean_market_detail: KrMarketDetail | None = Field(default=None, alias="koreanMarketDetail")


class StockWarning(TossInvestModel):
    """Trading warning attached to a stock."""

    warning_type: str = Field(alias="warningType")
    start_date: str | None = Field(default=None, alias="startDate")
    end_date: str | None = Field(default=None, alias="endDate")
    exchange: str | None = None


class ListedStock(TossInvestModel):
    """Stock directory entry for a single exchange."""

    symbol: str
    name: str
    security_type: str = Field(alias="securityType")
    is_common_share: bool = Field(alias="isCommonShare")
    isin_code: str = Field(alias="isinCode")


class InvestorTradingVolume(TossInvestModel):
    """Shares bought and sold by an investor group."""

    buy_volume: str = Field(alias="buyVolume")
    sell_volume: str = Field(alias="sellVolume")
    net_buy_volume: str = Field(alias="netBuyVolume")


class StockInstitutionTradingBreakdown(TossInvestModel):
    """Share volumes by institutional investor category."""

    financial_investment: InvestorTradingVolume = Field(alias="financialInvestment")
    insurance: InvestorTradingVolume
    trust: InvestorTradingVolume
    private_equity_fund: InvestorTradingVolume = Field(alias="privateEquityFund")
    bank: InvestorTradingVolume
    other_financial_institution: InvestorTradingVolume = Field(alias="otherFinancialInstitution")
    pension_fund: InvestorTradingVolume = Field(alias="pensionFund")


class StockInstitutionTradingVolume(TossInvestModel):
    """Institutional share volumes with an optional final breakdown."""

    buy_volume: str = Field(alias="buyVolume")
    sell_volume: str = Field(alias="sellVolume")
    net_buy_volume: str = Field(alias="netBuyVolume")
    breakdown: StockInstitutionTradingBreakdown | None = None


class ForeignerHolding(TossInvestModel):
    """Foreign ownership and the applicable holding limit."""

    holding_quantity: str = Field(alias="holdingQuantity")
    limit_quantity: str = Field(alias="limitQuantity")
    holding_rate: str = Field(alias="holdingRate")


class CfdBalance(TossInvestModel):
    """Long and short contract-for-difference balances."""

    buy_balance_quantity: str = Field(alias="buyBalanceQuantity")
    buy_balance_rate: str = Field(alias="buyBalanceRate")
    sell_balance_quantity: str = Field(alias="sellBalanceQuantity")
    sell_balance_rate: str = Field(alias="sellBalanceRate")


class StockInvestorTradingRecord(TossInvestModel):
    """KR stock volumes, including provisional figures during trading."""

    date: str
    updated_at: str = Field(alias="updatedAt")
    individual: InvestorTradingVolume | None = None
    foreigner: InvestorTradingVolume
    institution: StockInstitutionTradingVolume
    other_corporation: InvestorTradingVolume | None = Field(default=None, alias="otherCorporation")
    foreigner_holding: ForeignerHolding | None = Field(default=None, alias="foreignerHolding")
    cfd: CfdBalance | None = None


class StockInvestorTradingResponse(TossInvestModel):
    """Daily investor volumes with an inclusive next date."""

    next_until: str | None = Field(default=None, alias="nextUntil")
    records: list[StockInvestorTradingRecord]


class ProgramTradingVolume(TossInvestModel):
    """Share volumes for a program trading strategy."""

    buy_volume: str = Field(alias="buyVolume")
    sell_volume: str = Field(alias="sellVolume")
    net_buy_volume: str = Field(alias="netBuyVolume")


class ProgramTradeRecord(TossInvestModel):
    """Daily arbitrage and non-arbitrage program trades."""

    date: str
    arbitrage: ProgramTradingVolume
    non_arbitrage: ProgramTradingVolume = Field(alias="nonArbitrage")


class ProgramTradesResponse(TossInvestModel):
    """Daily program trading volumes with an inclusive next date."""

    next_until: str | None = Field(default=None, alias="nextUntil")
    records: list[ProgramTradeRecord]


class ShortSellingRecord(TossInvestModel):
    """Short sale volumes, amounts, and shares of total trading."""

    date: str
    updated_at: str = Field(alias="updatedAt")
    short_selling_volume: str = Field(alias="shortSellingVolume")
    short_selling_amount: str = Field(alias="shortSellingAmount")
    short_selling_volume_rate: str | None = Field(default=None, alias="shortSellingVolumeRate")
    short_selling_amount_rate: str | None = Field(default=None, alias="shortSellingAmountRate")


class ShortSellingResponse(TossInvestModel):
    """Daily short sales with an inclusive next date."""

    next_until: str | None = Field(default=None, alias="nextUntil")
    records: list[ShortSellingRecord]


class CreditTradeDetail(TossInvestModel):
    """New loans, repayments, and outstanding balances."""

    new_quantity: str = Field(alias="newQuantity")
    return_quantity: str = Field(alias="returnQuantity")
    balance_quantity: str = Field(alias="balanceQuantity")
    balance_rate: str = Field(alias="balanceRate")
    trading_rate: str = Field(alias="tradingRate")


class CreditTradeRecord(TossInvestModel):
    """Margin loans and stock loans for one trading day."""

    date: str
    updated_at: str = Field(alias="updatedAt")
    margin_loan: CreditTradeDetail | None = Field(default=None, alias="marginLoan")
    stock_loan: CreditTradeDetail | None = Field(default=None, alias="stockLoan")


class CreditTradesResponse(TossInvestModel):
    """Daily credit trades with an inclusive next date."""

    next_until: str | None = Field(default=None, alias="nextUntil")
    records: list[CreditTradeRecord]


class SecuritiesLendingRecord(TossInvestModel):
    """Daily lending activity and outstanding securities."""

    date: str
    updated_at: str = Field(alias="updatedAt")
    execution_quantity: str = Field(alias="executionQuantity")
    repayment_quantity: str = Field(alias="repaymentQuantity")
    balance_quantity: str = Field(alias="balanceQuantity")
    balance_amount: str = Field(alias="balanceAmount")


class SecuritiesLendingResponse(TossInvestModel):
    """Daily securities lending balances with an inclusive next date."""

    next_until: str | None = Field(default=None, alias="nextUntil")
    records: list[SecuritiesLendingRecord]


class ExchangeRateResponse(TossInvestModel):
    """Currency exchange-rate result."""

    base_currency: str = Field(alias="baseCurrency")
    quote_currency: str = Field(alias="quoteCurrency")
    rate: str
    mid_rate: str = Field(alias="midRate")
    basis_point: str = Field(alias="basisPoint")
    rate_change_type: str = Field(alias="rateChangeType")
    valid_from: str = Field(alias="validFrom")
    valid_until: str = Field(alias="validUntil")


class MarketSession(TossInvestModel):
    """Market session window with start and end times."""

    start_time: str = Field(alias="startTime")
    end_time: str = Field(alias="endTime")
    single_price_auction_start_time: str | None = Field(
        default=None, alias="singlePriceAuctionStartTime"
    )
    single_price_auction_end_time: str | None = Field(
        default=None, alias="singlePriceAuctionEndTime"
    )


class IntegratedHour(TossInvestModel):
    """Integrated Korean market session hours."""

    pre_market: MarketSession | None = Field(default=None, alias="preMarket")
    regular_market: MarketSession | None = Field(default=None, alias="regularMarket")
    after_market: MarketSession | None = Field(default=None, alias="afterMarket")


class KrMarketDay(TossInvestModel):
    """Korean market calendar day."""

    date: str
    integrated: IntegratedHour | None = None


class KrMarketCalendarResponse(TossInvestModel):
    """Korean market calendar response centered on the requested date."""

    today: KrMarketDay
    previous_business_day: KrMarketDay = Field(alias="previousBusinessDay")
    next_business_day: KrMarketDay = Field(alias="nextBusinessDay")


class UsMarketDay(TossInvestModel):
    """US market calendar day."""

    date: str
    day_market: MarketSession | None = Field(default=None, alias="dayMarket")
    pre_market: MarketSession | None = Field(default=None, alias="preMarket")
    regular_market: MarketSession | None = Field(default=None, alias="regularMarket")
    after_market: MarketSession | None = Field(default=None, alias="afterMarket")


class UsMarketCalendarResponse(TossInvestModel):
    """US market calendar response centered on the requested date."""

    today: UsMarketDay
    previous_business_day: UsMarketDay = Field(alias="previousBusinessDay")
    next_business_day: UsMarketDay = Field(alias="nextBusinessDay")


class RankingPrice(TossInvestModel):
    """Last price and change relative to the ranking reference price."""

    last_price: str = Field(alias="lastPrice")
    base_price: str = Field(alias="basePrice")
    change_rate: str | None = Field(default=None, alias="changeRate")


class RankingItem(TossInvestModel):
    """Stock rank, price, and trading activity."""

    rank: int
    symbol: str
    currency: str
    price: RankingPrice
    trading_volume: str = Field(alias="tradingVolume")
    trading_amount: str = Field(alias="tradingAmount")


class RankingResponse(TossInvestModel):
    """Ranked stocks and the time the ranking was calculated."""

    ranked_at: str | None = Field(default=None, alias="rankedAt")
    rankings: list[RankingItem]


class NetBuyRankingItem(TossInvestModel):
    """Stock ranked by net purchases in KRW."""

    rank: int
    symbol: str
    currency: str
    net_buy_amount: str = Field(alias="netBuyAmount")


class NetSellRankingItem(TossInvestModel):
    """Stock ranked by net sales in KRW."""

    rank: int
    symbol: str
    currency: str
    net_sell_amount: str = Field(alias="netSellAmount")


class InvestorNetTradingRanking(TossInvestModel):
    """Net purchases and sales for one investor group."""

    ranked_at: str | None = Field(alias="rankedAt")
    net_buy_rankings: list[NetBuyRankingItem] = Field(alias="netBuyRankings")
    net_sell_rankings: list[NetSellRankingItem] = Field(alias="netSellRankings")


class InvestorTradingRankingResponse(TossInvestModel):
    """KR net trading rankings by investor group."""

    foreigner: InvestorNetTradingRanking
    institution: InvestorNetTradingRanking
    individual: InvestorNetTradingRanking


class MarketIndicatorPriceResponse(TossInvestModel):
    """Latest index level or Korean government bond yield."""

    symbol: str
    timestamp: str | None = None
    last_price: str = Field(alias="lastPrice")


class MarketIndicatorCandle(TossInvestModel):
    """OHLCV values for a market indicator."""

    timestamp: str
    open_price: str = Field(alias="openPrice")
    high_price: str = Field(alias="highPrice")
    low_price: str = Field(alias="lowPrice")
    close_price: str = Field(alias="closePrice")
    volume: str


class MarketIndicatorCandlePageResponse(TossInvestModel):
    """Indicator candles and the next inclusive timestamp."""

    candles: list[MarketIndicatorCandle]
    next_before: str | None = Field(default=None, alias="nextBefore")


class InvestorTradingAmount(TossInvestModel):
    """Gross purchases and sales in KRW."""

    buy_amount: str = Field(alias="buyAmount")
    sell_amount: str = Field(alias="sellAmount")


class InstitutionTradingBreakdown(TossInvestModel):
    """Amounts traded by institutional investor category."""

    financial_investment: InvestorTradingAmount = Field(alias="financialInvestment")
    insurance: InvestorTradingAmount
    trust: InvestorTradingAmount
    private_equity_fund: InvestorTradingAmount = Field(alias="privateEquityFund")
    bank: InvestorTradingAmount
    other_financial_institution: InvestorTradingAmount = Field(alias="otherFinancialInstitution")
    pension_fund: InvestorTradingAmount = Field(alias="pensionFund")


class InstitutionTradingAmount(TossInvestModel):
    """Aggregate and detailed institutional trading amounts."""

    buy_amount: str = Field(alias="buyAmount")
    sell_amount: str = Field(alias="sellAmount")
    breakdown: InstitutionTradingBreakdown


class InvestorTradingRecord(TossInvestModel):
    """Market-wide trading amounts by investor group in KRW."""

    date: str
    updated_at: str = Field(alias="updatedAt")
    individual: InvestorTradingAmount
    foreigner: InvestorTradingAmount
    institution: InstitutionTradingAmount
    other_corporation: InvestorTradingAmount = Field(alias="otherCorporation")


class InvestorTradingResponse(TossInvestModel):
    """KRX trading amounts with an inclusive next date."""

    next_until: str | None = Field(default=None, alias="nextUntil")
    records: list[InvestorTradingRecord]


class Sector(TossInvestModel):
    """A node in the sector hierarchy."""

    sector_id: str = Field(alias="sectorId")
    name: str
    depth: int
    parent_sector_id: str | None = Field(alias="parentSectorId")


class SectorsResponse(TossInvestModel):
    """Sector directory including parent-child relationships."""

    sectors: list[Sector]


class SectorChangeRate(TossInvestModel):
    """Return over a single sector performance period."""

    duration: str
    change_rate: str | None = Field(alias="changeRate")


class SectorPerformance(TossInvestModel):
    """Sector returns over the available periods."""

    change_rates: list[SectorChangeRate] = Field(alias="changeRates")


class SectorDetailResponse(TossInvestModel):
    """Sector description and performance for a selected market."""

    sector_id: str = Field(alias="sectorId")
    name: str
    depth: int
    parent_sector_id: str | None = Field(alias="parentSectorId")
    summary: str | None
    performance: SectorPerformance


class SectorStock(TossInvestModel):
    """Sector constituent and available trading metrics."""

    symbol: str
    name: str
    volume: str | None
    trading_amount: str | None = Field(alias="tradingAmount")
    market_capitalization: str | None = Field(alias="marketCapitalization")
    currency: str


class SectorStocksResponse(TossInvestModel):
    """Stocks in a sector for a selected market."""

    stocks: list[SectorStock]


class SectorEtf(TossInvestModel):
    """ETF identifier and display name."""

    symbol: str
    name: str


class SectorEtfsResponse(TossInvestModel):
    """ETFs associated with a sector for a selected market."""

    etfs: list[SectorEtf]


class SectorRankingItem(TossInvestModel):
    """Sector rank and market metrics."""

    rank: int
    sector_id: str = Field(alias="sectorId")
    name: str
    change_rate: str | None = Field(alias="changeRate")
    trading_amount: str | None = Field(alias="tradingAmount")
    market_capitalization: str | None = Field(alias="marketCapitalization")
    currency: str


class SectorRankingResponse(TossInvestModel):
    """Ranked sectors for a selected market and period."""

    rankings: list[SectorRankingItem]


class Account(TossInvestModel):
    """Account record used to choose the X-Tossinvest-Account value."""

    account_no: str = Field(alias="accountNo")
    account_seq: int = Field(alias="accountSeq")
    account_type: str = Field(alias="accountType")


class Price(TossInvestModel):
    """Currency bucket used by account and asset overview totals."""

    krw: str
    usd: str | None = None


class OverviewMarketValue(TossInvestModel):
    """Portfolio-level market value summary."""

    amount: Price
    amount_after_cost: Price = Field(alias="amountAfterCost")


class OverviewProfitLoss(TossInvestModel):
    """Portfolio-level profit and loss summary."""

    amount: Price
    amount_after_cost: Price = Field(alias="amountAfterCost")
    rate: str
    rate_after_cost: str = Field(alias="rateAfterCost")


class OverviewDailyProfitLoss(TossInvestModel):
    """Portfolio-level daily profit and loss summary."""

    amount: Price
    rate: str


class MarketValue(TossInvestModel):
    """Position-level market value summary."""

    purchase_amount: str = Field(alias="purchaseAmount")
    amount: str
    amount_after_cost: str = Field(alias="amountAfterCost")


class ProfitLoss(TossInvestModel):
    """Position-level profit and loss summary."""

    amount: str
    amount_after_cost: str = Field(alias="amountAfterCost")
    rate: str
    rate_after_cost: str = Field(alias="rateAfterCost")


class DailyProfitLoss(TossInvestModel):
    """Position-level daily profit and loss summary."""

    amount: str
    rate: str


class Cost(TossInvestModel):
    """Commission and tax cost summary."""

    commission: str
    tax: str | None = None


class HoldingsItem(TossInvestModel):
    """Single holding item in the holdings overview."""

    symbol: str
    name: str
    market_country: str = Field(alias="marketCountry")
    currency: str
    quantity: str
    last_price: str = Field(alias="lastPrice")
    average_purchase_price: str = Field(alias="averagePurchasePrice")
    market_value: MarketValue = Field(alias="marketValue")
    profit_loss: ProfitLoss = Field(alias="profitLoss")
    daily_profit_loss: DailyProfitLoss = Field(alias="dailyProfitLoss")
    cost: Cost


class HoldingsOverview(TossInvestModel):
    """Account holdings overview with totals and position items."""

    total_purchase_amount: Price = Field(alias="totalPurchaseAmount")
    market_value: OverviewMarketValue = Field(alias="marketValue")
    profit_loss: OverviewProfitLoss = Field(alias="profitLoss")
    daily_profit_loss: OverviewDailyProfitLoss = Field(alias="dailyProfitLoss")
    items: list[HoldingsItem]


class Transaction(TossInvestModel):
    """Account activity with settlement details and signed cash flows."""

    transaction_type: str = Field(alias="transactionType")
    market_country: str = Field(alias="marketCountry")
    currency: str
    symbol: str | None
    asset_class: str | None = Field(alias="assetClass")
    isin_code: str | None = Field(alias="isinCode")
    quantity: str | None
    filled_price: str | None = Field(alias="filledPrice")
    amount: str | None
    commission: str
    tax: str
    net_amount: str | None = Field(alias="netAmount")
    exchange_rate: str | None = Field(alias="exchangeRate")
    settlement_date: str = Field(alias="settlementDate")
    settled: bool
    transaction_time: str | None = Field(alias="transactionTime")
    is_cancellation: bool = Field(alias="isCancellation")


class PaginatedTransactionResponse(TossInvestModel):
    """Account transactions with a cursor for the next page."""

    transactions: list[Transaction]
    next_cursor: str | None = Field(alias="nextCursor")
    has_next: bool = Field(alias="hasNext")


class OrderCreateRequest(TossInvestRequestModel):
    """Request body for creating a live order.

    Exactly one of ``quantity`` or ``order_amount`` must be provided. Limit
    orders require ``price``; market orders must not include ``price``.
    Amount-based orders are constrained by the official API to US market-order
    flows and must not include ``time_in_force``.
    Fractional ``quantity`` values are supported only for US market sell orders
    and can include at most six decimal places. Use ``OPG`` for the Korean
    opening auction and ``CLS`` for US limit orders at the close.

    This model validates obvious SDK-side invariants before the HTTP request is
    sent, but it does not guarantee that the exchange, market session, buying
    power, or broker-side business rules will accept the order.
    """

    client_order_id: str | None = Field(default=None, alias="clientOrderId")
    symbol: str
    side: OrderSide
    order_type: OrderType = Field(alias="orderType")
    time_in_force: OrderTimeInForce | None = Field(default=None, alias="timeInForce")
    quantity: str | None = None
    order_amount: str | None = Field(default=None, alias="orderAmount")
    price: str | None = None
    confirm_high_value_order: bool | None = Field(default=None, alias="confirmHighValueOrder")

    @model_validator(mode="after")
    def validate_quantity_or_amount(self) -> Self:
        """Validate SDK-side order invariants before a request is sent."""
        has_quantity = self.quantity is not None
        has_amount = self.order_amount is not None
        if has_quantity == has_amount:
            msg = "Exactly one of quantity or order_amount must be provided."
            raise ValueError(msg)
        self._validate_market()
        if self.quantity is not None:
            self._validate_fractional_quantity()
        if self.order_amount is not None:
            if self.order_type != "MARKET":
                msg = "Amount-based orders require order_type='MARKET'."
                raise ValueError(msg)
            if self.time_in_force is not None:
                msg = "Amount-based orders must not include time_in_force."
                raise ValueError(msg)
        if self.order_type == "LIMIT" and self.price is None:
            msg = "Limit orders require price."
            raise ValueError(msg)
        if self.order_type == "MARKET" and self.price is not None:
            msg = "Market orders must not include price."
            raise ValueError(msg)
        return self

    def _validate_market(self) -> None:
        is_kr = _KRX_SYMBOL_PATTERN.fullmatch(self.symbol) is not None
        if self.time_in_force == "OPG" and not is_kr:
            raise ValueError("OPG requires a Korean stock.")
        if self.time_in_force == "CLS" and (is_kr or self.order_type != "LIMIT"):
            raise ValueError("CLS requires a US limit order.")
        if self.order_amount is not None and is_kr:
            raise ValueError("Amount-based orders require a US stock.")

    def _validate_fractional_quantity(self) -> None:
        """Validate fractional quantity rules for US market sell orders."""
        quantity = self.quantity
        if quantity is None:
            return
        _whole, separator, fractional = quantity.partition(".")
        if not separator:
            return
        if len(fractional) > 6:
            msg = "Fractional quantity supports at most 6 decimal places."
            raise ValueError(msg)
        if (
            self.side != "SELL"
            or self.order_type != "MARKET"
            or _KRX_SYMBOL_PATTERN.fullmatch(self.symbol)
        ):
            msg = "Fractional quantity is only supported for US market sell orders."
            raise ValueError(msg)


class OrderModifyRequest(TossInvestRequestModel):
    """Request body for modifying an existing order.

    Limit modifications require ``price``; market modifications must not
    include ``price``. The official API validates market-specific quantity
    rules such as requiring it for Korean stocks and rejecting it for US stocks.
    The SDK preserves the official field names when serializing this model.
    """

    order_type: OrderType = Field(alias="orderType")
    quantity: str | None = None
    price: str | None = None
    confirm_high_value_order: bool | None = Field(default=None, alias="confirmHighValueOrder")

    @model_validator(mode="after")
    def validate_price_for_order_type(self) -> Self:
        """Validate SDK-side modification invariants before a request is sent."""
        if self.order_type == "LIMIT" and self.price is None:
            msg = "Limit modifications require price."
            raise ValueError(msg)
        if self.order_type == "MARKET" and self.price is not None:
            msg = "Market modifications must not include price."
            raise ValueError(msg)
        return self


class OrderResponse(TossInvestModel):
    """Order creation response with the server order identifier."""

    order_id: str = Field(alias="orderId")
    client_order_id: str | None = Field(default=None, alias="clientOrderId")


class OrderOperationResponse(TossInvestModel):
    """Response returned by order modification and cancellation."""

    order_id: str = Field(alias="orderId")


class OrderExecution(TossInvestModel):
    """Execution details embedded in an order response."""

    filled_quantity: str = Field(alias="filledQuantity")
    average_filled_price: str | None = Field(alias="averageFilledPrice")
    filled_amount: str | None = Field(alias="filledAmount")
    commission: str | None
    tax: str | None
    filled_at: str | None = Field(alias="filledAt")
    settlement_date: str | None = Field(alias="settlementDate")


class Order(TossInvestModel):
    """Order detail returned by order history endpoints."""

    order_id: str = Field(alias="orderId")
    symbol: str
    side: str
    order_type: str = Field(alias="orderType")
    time_in_force: str = Field(alias="timeInForce")
    status: str
    quantity: str
    currency: str
    ordered_at: str = Field(alias="orderedAt")
    execution: OrderExecution
    price: str | None = None
    order_amount: str | None = Field(default=None, alias="orderAmount")
    canceled_at: str | None = Field(default=None, alias="canceledAt")


class PaginatedOrderResponse(TossInvestModel):
    """Order list response with cursor metadata."""

    orders: list[Order]
    next_cursor: str | None = Field(alias="nextCursor")
    has_next: bool = Field(alias="hasNext")


class BuyingPowerResponse(TossInvestModel):
    """Buying-power result for the requested currency."""

    currency: str
    cash_buying_power: str = Field(alias="cashBuyingPower")


class SellableQuantityResponse(TossInvestModel):
    """Sellable quantity result for the requested symbol."""

    sellable_quantity: str = Field(alias="sellableQuantity")


class Commission(TossInvestModel):
    """Commission rule returned for an account."""

    market_country: str = Field(alias="marketCountry")
    commission_rate: str = Field(alias="commissionRate")
    start_date: str | None = Field(default=None, alias="startDate")
    end_date: str | None = Field(default=None, alias="endDate")


class ConditionRequest(TossInvestRequestModel):
    """Price trigger and order side for one leg of a conditional order."""

    order_side: OrderSide = Field(alias="orderSide")
    trigger_price: str = Field(alias="triggerPrice", pattern=r"^\d+(\.\d+)?$", max_length=30)
    order_price: str | None = Field(
        default=None, alias="orderPrice", pattern=r"^\d+(\.\d+)?$", max_length=30
    )


class _ConditionalOrderRequest(TossInvestRequestModel):
    """Shared terms for creating or replacing a conditional order."""

    order_group_type: ConditionalOrderType = Field(alias="type")
    quantity: str = Field(pattern=r"^\d+(\.\d+)?$", max_length=30)
    order_type: OrderType = Field(alias="orderType")
    expire_date: str = Field(alias="expireDate", pattern=r"^\d{4}-\d{2}-\d{2}$")
    first: ConditionRequest
    second: ConditionRequest | None = None
    confirm_high_value_order: bool | None = Field(default=None, alias="confirmHighValueOrder")

    @field_validator("expire_date")
    @classmethod
    def validate_expire_date(cls, value: str) -> str:
        """Require a valid calendar date and preserve the YYYY-MM-DD string."""
        date.fromisoformat(value)
        return value

    @model_validator(mode="after")
    def validate_conditions(self) -> Self:
        """Check leg count, order prices, and the required sequence of sides."""
        if self.order_group_type == "SINGLE":
            if self.second is not None:
                raise ValueError("SINGLE must not include a second condition.")
        else:
            self._validate_pair()
        for leg in (self.first, self.second):
            if leg is None:
                continue
            if self.order_type == "LIMIT" and leg.order_price is None:
                raise ValueError("LIMIT requires order_price on every condition.")
            if self.order_type == "MARKET" and leg.order_price is not None:
                raise ValueError("MARKET must not include order_price.")
        return self

    def _validate_pair(self) -> None:
        if self.second is None or self.order_type != "LIMIT":
            raise ValueError("OCO and OTO require two conditions and LIMIT orders.")
        first_side = "SELL" if self.order_group_type == "OCO" else "BUY"
        if self.first.order_side != first_side or self.second.order_side != "SELL":
            msg = f"{self.order_group_type} requires {first_side} followed by SELL."
            raise ValueError(msg)
        first_price = Decimal(self.first.trigger_price)
        if self.order_group_type == "OCO" and first_price <= Decimal(self.second.trigger_price):
            raise ValueError("The first OCO trigger price must exceed the second.")


class ConditionalOrderCreateRequest(_ConditionalOrderRequest):
    """Create a conditional order with an optional client idempotency key."""

    symbol: str = Field(min_length=1)
    client_order_id: str | None = Field(
        default=None, alias="clientOrderId", pattern=r"^[a-zA-Z0-9_-]+$", max_length=36
    )


class ConditionalOrderModifyRequest(_ConditionalOrderRequest):
    """Replace all terms of an existing conditional order on the same symbol."""


class ConditionalOrderResponse(TossInvestModel):
    """Replacement identifier after a conditional order modification."""

    conditional_order_id: str = Field(alias="conditionalOrderId")


class ConditionalOrderCreateResponse(TossInvestModel):
    """New conditional order identifier and optional idempotency key."""

    conditional_order_id: str = Field(alias="conditionalOrderId")
    client_order_id: str | None = Field(default=None, alias="clientOrderId")


class ConditionalOrderCondition(TossInvestModel):
    """A monitored condition and any order it has triggered."""

    condition_type: str = Field(alias="type")
    status: str
    order_side: str = Field(alias="orderSide")
    trigger_price: str | None = Field(default=None, alias="triggerPrice")
    target_profit_rate: str | None = Field(default=None, alias="targetProfitRate")
    order_price: str | None = Field(default=None, alias="orderPrice")
    triggered_order_id: str | None = Field(default=None, alias="triggeredOrderId")


class ConditionalOrderDetailResponse(TossInvestModel):
    """Conditional order and current state of each monitored condition."""

    conditional_order_id: str = Field(alias="conditionalOrderId")
    order_group_type: str = Field(alias="type")
    status: str
    symbol: str
    market: str
    quantity: str
    order_type: str = Field(alias="orderType")
    expire_date: str | None = Field(default=None, alias="expireDate")
    first: ConditionalOrderCondition
    second: ConditionalOrderCondition | None = None
    created_at: str = Field(alias="createdAt")


class PaginatedConditionalOrderResponse(TossInvestModel):
    """Conditional orders and a cursor for the next page."""

    conditional_orders: list[ConditionalOrderDetailResponse] = Field(alias="conditionalOrders")
    next_cursor: str | None = Field(default=None, alias="nextCursor")
    has_next: bool = Field(alias="hasNext")


def parse_model[ModelT: TossInvestModel](model: type[ModelT], data: object) -> ModelT:
    """Validate one API result object as the requested SDK model."""
    return model.model_validate(data)


def parse_model_list[ModelT: TossInvestModel](model: type[ModelT], data: object) -> list[ModelT]:
    """Validate a list API result as a list of SDK models."""
    if not isinstance(data, list):
        msg = "Expected the API result to be a list."
        raise ValueError(msg)
    return [model.model_validate(item) for item in data]
