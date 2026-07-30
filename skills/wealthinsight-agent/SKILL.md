---
name: wealthinsight-agent
description: Record and retrieve personal bookkeeping data in WealthInsight (资产观察) through its scoped Agent API, including assets, balance changes, income and expense records, stock or fund trades, net-worth context, and cash-flow runway. Use when a user asks an AI agent to keep books, do bookkeeping, log spending or income, record a transaction, update an account balance, track an investment trade, review personal finances, or says 记账、记录开销、记录收支、资产记账、账务记录、录入交易、更新资产、股票基金操作记录, especially when they mention WealthInsight, 资产观察, getwealthinsight.com, or a wiag_ Agent Token.
---

# WealthInsight Agent

Use WealthInsight as the user's personal-finance system of record through its scoped HTTP API.

## Connect safely

1. Set the API base to `https://getwealthinsight.com/api/v1`.
2. If no `wiag_` token is available, direct the user to
   `https://getwealthinsight.com/pages/agent-access.html`.
3. Ask for only the scopes required by the task. Never request an account password, browser JWT,
   cookie, or unrestricted credential.
4. Keep the token in memory or an environment variable for the active task. Never print, persist,
   or commit it.
5. Make `GET /agent/me` the first authenticated request. Require a JSON response containing
   `user`, `token`, and `scopes`.
6. Stop if the response is HTML, even with status 200; this means the API is not reachable at the
   selected base URL.

Use this request pattern:

```bash
curl -sS \
  -H "Authorization: Bearer $WI_TOKEN" \
  -H "Accept: application/json" \
  "https://getwealthinsight.com/api/v1/agent/me"
```

Handle `401` by asking for a valid token. Handle `403` by naming the missing scope and directing the
user to edit the active token on the Agent Access page.

## Record bookkeeping entries

Read [references/api.md](references/api.md) before constructing a request.

1. Interpret the user's entry and determine whether it is an asset, asset transaction, security
   trade, or recurring expense.
2. Read `GET /agent/context` when an existing asset/account ID or current state is needed. Do not
   probe resource-specific GET endpoints.
3. Resolve dates, currency, amount sign, transaction mode, and target account from the user's
   request and returned context.
4. Treat an explicit request such as “record this” or “帮我记一笔” as authorization to create that
   record. Ask a concise question only when a required field or target account is ambiguous.
5. Send the smallest applicable POST request.
6. Report the created record, amount, date, target, and returned identifier. Never claim success
   unless the API confirms it.

For asset value changes, prefer `mode: "delta"` unless the user explicitly supplies a resulting
balance or asks to set/correct the balance. Use `mode: "absolute"` only for that explicit intent.

For stock and fund operations, use the security-trade ledger. Do not assume a security trade also
changes the linked asset account's total value; record a separate asset transaction only if the user
asks to update that account valuation.

## Read or review finances

Use only `GET /agent/context` for profile, assets, transactions, securities, expenses, runway, and AI
history. The response includes only sections allowed by the token's scopes. State which requested
sections are unavailable rather than treating omitted sections as empty data.

Summarize records without inventing classifications or currency conversion. Keep amounts in their
recorded currency unless the user asks for conversion.

## Guardrails

- Use least-privilege scopes.
- Send the token only to `https://getwealthinsight.com/api/v1`.
- Never execute a real payment, bank transfer, or brokerage order. This skill records events only.
- Avoid duplicates. Reuse a stable `external_id` for imported security trades when available.
- Confirm before destructive or corrective writes that overwrite a balance, unless the user
  explicitly requested that exact correction.
- Do not retry a POST after an uncertain network failure until checking whether the record already
  exists in `/agent/context`.
