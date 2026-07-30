# WealthInsight Agent Skill

[简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [Español](README.es.md)

An installable skill that lets OpenAI Codex, Claude Code, and other AI agents create a
WealthInsight account—with user-controlled email verification—and securely keep personal books.

[WealthInsight](https://getwealthinsight.com) is an agent-ready personal finance system for expense
logging, asset transactions, net-worth tracking, cash-flow runway, and stock or fund trade records.

## Why use it?

- Tell your agent “record my $12 lunch” instead of opening another form.
- Keep income, expenses, account balances, and investments in one ledger.
- Let a new agent enroll an account and issue its own least-privilege token.
- Share only scoped `wiag_` credentials, never a password or browser session.
- Use the same workflow in English, Chinese, Japanese, Spanish, and other languages.

The skill records financial events. It cannot make payments, bank transfers, or brokerage orders.

## Install

### OpenAI Codex

Ask Codex:

```text
Install the wealthinsight-agent skill from
https://github.com/StupidHod/wealthinsight-agent-skill/tree/main/skills/wealthinsight-agent
```

### Claude Code

Copy `skills/wealthinsight-agent` to:

```text
~/.claude/skills/wealthinsight-agent
```

## Start in one sentence

Existing account:

```text
Use $wealthinsight-agent to record a USD 12 lunch expense today.
```

New account:

```text
Use $wealthinsight-agent to create my bookkeeping account and record my first expense.
```

For a new account, the agent asks for consent and an email you control, sends the official
verification code, then waits for you to retrieve it. After verification, the agent creates a
short-lived, least-privilege `wiag_` token. The bundled enrollment helper keeps the generated
password and token in a local `0600` credentials file without printing them. It cannot bypass the
human email proof.

After every important write, the skill links to the relevant WealthInsight page so you can review,
edit, import, or otherwise manage your own data. Agent permissions remain editable and revocable
from the [Agent Access page](https://getwealthinsight.com/pages/agent-access.html).

## Safety

- Explicit consent is required before registration or sending verification email.
- Passwords must use a local secret input and must not be pasted into chat.
- Registration sessions are discarded after issuing a scoped Agent Token.
- Token permissions are separated by assets, transactions, expenses, securities, and reads.
- The API and skill instructions are public and auditable.

Read the complete [skill instructions](skills/wealthinsight-agent/SKILL.md) and
[account enrollment flow](skills/wealthinsight-agent/references/account-enrollment.md). Website
handoff links are documented in
[Manage data on WealthInsight](skills/wealthinsight-agent/references/manage-on-website.md).

## License

[MIT](LICENSE)
