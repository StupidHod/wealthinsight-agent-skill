# Agent-assisted account enrollment

Use this workflow only when the user explicitly asks the agent to create a WealthInsight account.
The user must control the email inbox and complete email verification.

## Security boundary

- Do not create an account without explicit user consent.
- Do not invent an email address or use a disposable inbox unless the user explicitly owns and
  approves it.
- Do not ask the user to paste an account password into chat.
- Prefer `scripts/enroll.py`, which generates the password locally and stores it with the Agent Token
  in a user-approved credentials file with mode `0600`.
- Never print, log, commit, or read the saved account password back into model context.
- Keep the returned user JWT in memory only. Use it solely to create the scoped Agent Token, then
  discard it.

## Step 1: obtain consent and email

Explain that WealthInsight will send a six-digit code to a user-controlled email address. Ask the
user for that email and confirmation to send the message.

Do not send the email until the user confirms.

## Preferred automated workflow

Run from the installed skill directory:

```bash
python3 scripts/enroll.py --email USER_CONTROLLED_EMAIL
```

The script:

1. requires the user to type `ENROLL`;
2. sends the official email verification code;
3. reads the code without echoing it;
4. generates a strong account password locally;
5. creates the account and a least-privilege Agent Token;
6. validates the token with `/agent/me`; and
7. writes both credentials to `~/.config/wealthinsight/credentials.json` with restrictive
   permissions.

Use `--credentials-file PATH` only when the user chooses another secure location. Refuse to
overwrite an existing credential file; rotate access from the website instead.

The following manual requests document what the helper performs.

After enrollment, use `scripts/request.py` for Agent API calls. It reads only the `agent_token`
field, keeps it out of command arguments and output, and sends it only to the API base recorded in
the credentials file:

```bash
python3 scripts/request.py GET /agent/me
python3 scripts/request.py GET /agent/context
```

## Step 2: send the email code

```http
POST https://getwealthinsight.com/api/v1/auth/register/send-code
Content-Type: application/json

{"email":"USER_CONTROLLED_EMAIL"}
```

A successful response is generic JSON with a `message` and intentionally does not reveal whether
the email is already registered. A code is sent only to an eligible address outside the resend
cooldown and expires after ten minutes. If no code arrives, do not retry aggressively; ask the user
to check spam, then direct an existing user to the login and Agent Access pages.

## Step 3: verify and create the account

Ask the user to retrieve the code. Keep the email, password, and code out of logs. The helper
generates the password locally; the placeholder below is not a value to request in chat.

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
bootstrap credential; never display or persist it.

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
the user-approved credentials file or secret manager. Do not print it into chat.

## Step 5: validate and hand off

Discard the bootstrap JWT. Call:

```http
GET https://getwealthinsight.com/api/v1/agent/me
Authorization: Bearer wiag_…
Accept: application/json
```

Report the account email, Agent Token name, granted scopes, expiration, and successful validation
without exposing either token. Tell the user where the credentials file was written. Direct the user
to `https://getwealthinsight.com/` to manage data and to the Agent Access page to edit scopes or
revoke the token.
