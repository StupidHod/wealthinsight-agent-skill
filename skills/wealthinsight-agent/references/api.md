# WealthInsight Agent API

Base URL: `https://getwealthinsight.com/api/v1`

For new-account creation and automatic Agent Token bootstrap, read
[account-enrollment.md](account-enrollment.md).

## Read model

All authenticated reads except stories use:

```http
GET /agent/context
Authorization: Bearer wiag_…
```

Sections and scopes:

| Context section | Scope |
|---|---|
| `profile` | `read:profile` |
| `assets` | `read:assets` |
| `transactions` | `read:transactions` |
| `security_holdings`, `security_trades` | `read:securities` |
| `expenses` | `read:expenses` |
| `runway` | `read:runway` |
| `ai_history` | `read:ai-history` |

Do not call `GET /agent/assets`, `GET /agent/transactions`, or `GET /agent/expenses`; those read
routes do not exist.

Public discovery endpoints:

- `GET /agent/manifest`
- `GET /agent/openapi.json`

## Create an asset

`POST /agent/assets` · scope `write:assets`

```json
{
  "name": "招商银行活期",
  "category": "存款",
  "tier": "foundation",
  "owner": "招商银行",
  "currency": "CNY",
  "initial_amount": 50000,
  "initial_date": "2026-07-31"
}
```

`tier` is one of `foundation`, `preservation`, `growth`, or `speculation`. Supported currencies are
`CNY`, `USD`, `HKD`, and `JPY`.

## Record an asset transaction

`POST /agent/transactions` · scope `write:transactions`

```json
{
  "asset_id": 12,
  "tx_date": "2026-07-31",
  "amount": 2000,
  "mode": "delta",
  "tx_type": "deposit",
  "note": "工资结余"
}
```

Use `delta` to add the signed amount to the current value. Use `absolute` to set the resulting asset
value to `amount`.

## Record an expense

`POST /agent/expenses` · scope `write:expenses`

```json
{
  "expense_type": "daily",
  "name": "日常家用",
  "amount": 8000,
  "period": "monthly",
  "description": "吃喝水电交通"
}
```

`expense_type` is `mortgage_rent`, `daily`, or `annual`. `period` is `monthly` or `annual`.

## Record a stock or fund trade

`POST /agent/security-trades` · scope `write:securities`

```json
{
  "account_asset_id": 12,
  "security_type": "fund",
  "security_code": "110011",
  "security_name": "易方达中小盘",
  "side": "buy",
  "trade_date": "2026-07-31",
  "quantity": 1000,
  "unit_price": 2.52,
  "fee": 1.5,
  "currency": "CNY",
  "note": "月度定投",
  "external_id": "broker-order-20260731-1"
}
```

`side` is `buy` or `sell`. A sell that would make the dated holding negative is rejected.
`external_id` is optional and deduplicates a broker order.

## Refresh stock and fund prices

`POST /agent/security-prices/refresh` · scope `read:securities`

Refresh current positions using the shared recent-quote cache. The response includes refreshed
holdings, cache status, and per-symbol failures.

## Authentication errors

- `401`: invalid, expired, or revoked token.
- `403`: token lacks the required scope.
- `422`: payload validation failed; surface the API detail and correct only supported fields.
- HTML response: wrong routing or base URL. Stop rather than guessing another endpoint.
