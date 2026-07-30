# Agent-assisted account enrollment

Use this workflow only when the user explicitly asks the agent to create a WealthInsight account.
The user must control the email inbox and complete email verification.

## Security boundary

- Do not create an account without explicit user consent.
- Do not invent an email address or use a disposable inbox unless the user explicitly owns and
  approves it.
- Do not ask the user to paste an account password into chat.
- Have the user place a unique strong password in a local secret input or environment variable.
  Do not print, log, persist, or commit it.
- Require the user to save that password in their password manager before continuing.
- Keep the returned user JWT in memory only. Use it solely to create the scoped Agent Token, then
  discard it.

## Step 1: obtain consent and email

Explain that WealthInsight will send a six-digit code to a user-controlled email address. Ask the
user for that email and confirmation to send the message.

Do not send the email until the user confirms.

## Step 2: send the email code

```http
POST https://getwealthinsight.com/api/v1/auth/register/send-code
Content-Type: application/json

{"email":"USER_CONTROLLED_EMAIL"}
```

A successful response is JSON with a `message`. The code expires after ten minutes.

## Step 3: verify and create the account

Ask the user to retrieve the code. Keep the email, password, and code out of logs.

```http
POST https://getwealthinsight.com/api/v1/auth/register/verify
Content-Type: application/json

{
  "email": "USER_CONTROLLED_EMAIL",
  "password": "LOCAL_SECRET_INPUT",
  "verification_code": "USER_PROVIDED_CODE"
}
```

The password must contain at least eight characters, one uppercase letter, one lowercase letter, one
number, and one special character.

The response contains `access_token`, `token_type`, and `user`. Treat `access_token` as a temporary
bootstrap credential; never display it.

## Step 4: create the Agent Token

Use the bootstrap JWT only for this request:

```http
POST https://getwealthinsight.com/api/v1/agent/tokens
Authorization: Bearer USER_BOOTSTRAP_JWT
Content-Type: application/json

{
  "name": "Bookkeeping agent",
  "scopes": [
    "read:assets",
    "write:assets",
    "read:transactions",
    "write:transactions",
    "read:expenses",
    "write:expenses",
    "read:securities",
    "write:securities",
    "read:runway"
  ],
  "expires_in_days": 30
}
```

Remove any scopes not needed for the user's stated tasks. Valid expiry is 1–365 days.

The response includes a plaintext `token` beginning with `wiag_`; it is shown once. Store it only in
the user's chosen secret manager or active environment. Do not print it into chat.

## Step 5: validate and hand off

Discard the bootstrap JWT and password. Call:

```http
GET https://getwealthinsight.com/api/v1/agent/me
Authorization: Bearer wiag_…
Accept: application/json
```

Report the account email, Agent Token name, granted scopes, expiration, and successful validation
without exposing either token. Direct the user to the Agent Access page to edit scopes or revoke the
token.
