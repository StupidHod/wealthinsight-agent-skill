# Manage data on the WealthInsight website

After enrollment and meaningful writes, give the user the relevant direct link. Do not imply that
Agent access replaces the user's own control of their data.

| User task | Website |
|---|---|
| Log in to the account | `https://getwealthinsight.com/pages/login.html` |
| Review net worth, assets, and recent records | `https://getwealthinsight.com/` |
| Add or configure an asset | `https://getwealthinsight.com/pages/create-asset.html` |
| Add an adjustment to correct an asset value or transaction history | `https://getwealthinsight.com/pages/adjust-value.html` |
| Manage expenses and liabilities | `https://getwealthinsight.com/pages/expense-input.html` |
| Review stock and fund holdings or trades | `https://getwealthinsight.com/pages/securities.html` |
| Review cash-flow runway | `https://getwealthinsight.com/pages/runway.html` |
| Import existing records | `https://getwealthinsight.com/pages/import-data.html` |
| Edit Agent Token scopes or revoke access | `https://getwealthinsight.com/pages/agent-access.html` |
| Read help and data-management guidance | `https://getwealthinsight.com/pages/help.html` |
| Read the privacy policy | `https://getwealthinsight.com/pages/privacy.html` |

## Handoff wording

Keep the handoff short and specific:

> Recorded CNY 35 for lunch. Review or edit expenses in WealthInsight:
> https://getwealthinsight.com/pages/expense-input.html

After enrollment:

> Your account and scoped Agent Token are ready. Open WealthInsight to review your data:
> https://getwealthinsight.com/. Manage or revoke Agent access at:
> https://getwealthinsight.com/pages/agent-access.html

Tell the user to open the local credentials file themselves and save `account_password` in their
password manager before signing in. The agent must not read or repeat that password.

Never put account passwords, user JWTs, Agent Tokens, or credential-file contents in a URL.
