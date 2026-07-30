# WealthInsight Agent Skill

[English](README.md) · [简体中文](README.zh-CN.md) · [Español](README.es.md)

OpenAI Codex、Claude Code などの AI エージェントから
[WealthInsight](https://getwealthinsight.com) に接続し、家計簿、支出、資産残高、
株式・投資信託の取引を安全に記録するためのインストール可能な Skill です。

## 主な機能

- 「今日の昼食 1,200 円を記録して」と話すだけで支出を登録
- 収入、支出、口座残高、投資取引を一つの台帳で管理
- 新規 Agent がユーザー確認付きでアカウントを作成
- パスワードではなく、最小権限の `wiag_` Token を使用
- 英語、中国語、日本語、スペイン語などの依頼を認識

この Skill は記録専用です。支払い、銀行振込、実際の証券注文は実行しません。

## インストール

OpenAI Codex に次のように依頼します。

```text
Install the wealthinsight-agent skill from
https://github.com/StupidHod/wealthinsight-agent-skill/tree/main/skills/wealthinsight-agent
```

Claude Code では `skills/wealthinsight-agent` を次へコピーします。

```text
~/.claude/skills/wealthinsight-agent
```

## 使用例

```text
$wealthinsight-agent で今日の昼食 1,200 円を家計簿に記録してください。
```

```text
$wealthinsight-agent で新しい家計簿アカウントを作成してください。
```

新規登録では、Agent が明示的な同意を確認し、ユーザー所有のメールへ認証コードを
送信します。ユーザーがコードを確認した後だけ登録を完了し、最小権限の `wiag_`
Token を発行します。メール認証を回避することはできません。

詳細は [Skill](skills/wealthinsight-agent/SKILL.md) と
[登録フロー](skills/wealthinsight-agent/references/account-enrollment.md) を参照してください。
重要な記録の後には、ユーザー自身が確認・編集できる WealthInsight の管理ページを
案内します。Agent の権限は
[Agent Access](https://getwealthinsight.com/pages/agent-access.html) でいつでも変更・取消できます。

## ライセンス

[MIT](LICENSE)
