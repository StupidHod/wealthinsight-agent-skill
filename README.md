# WealthInsight Agent Skill

让 OpenAI Codex、Claude Code 等 AI Agent 在用户说“帮我记账”“记录这笔开销”或
“录入这次基金买入”时，连接到 [WealthInsight（资产观察）](https://getwealthinsight.com)
并安全地记录个人财务数据。

This repository provides an installable AI-agent skill for personal bookkeeping, expense logging,
asset transactions, net-worth tracking, and stock/fund trade records through the scoped
WealthInsight Agent API.

## 能做什么

- 记录资产账户及初始余额
- 记录收入、支出、存取款和资产余额变化
- 记录股票、基金买卖操作并避免重复导入
- 读取资产、交易、开销、证券持仓和现金流续航
- 使用 `wiag_` Agent Token 按任务授予最小权限

它只负责记账，不会发起真实付款、银行转账或证券交易。

## 安装

### OpenAI Codex

在 Codex 中说：

```text
Install the wealthinsight-agent skill from
https://github.com/StupidHod/wealthinsight-agent-skill/tree/main/skills/wealthinsight-agent
```

也可以将 `skills/wealthinsight-agent` 复制到本机的 Codex skills 目录。

### Claude Code

将 `skills/wealthinsight-agent` 复制到：

```text
~/.claude/skills/wealthinsight-agent
```

## 使用

1. 登录 WealthInsight，打开
   [Agent Access](https://getwealthinsight.com/pages/agent-access.html)。
2. 按任务创建最小权限的 `wiag_` Token。
3. 对 Agent 说“使用 WealthInsight 帮我记录今天 35 元午餐”或
   “把 1000 份基金买入记录到账户 12”。
4. Agent 会先验证 Token，再按 Skill 中的规则写入并报告结果。

示例提示：

```text
Use $wealthinsight-agent to record a CNY 35 lunch expense today.
```

```text
用 $wealthinsight-agent 帮我把今天工资到账 20,000 元记到招商银行活期。
```

## 安全设计

- Token 权限细分到资产、交易、开销、证券等读写范围
- Agent 不接触用户密码或浏览器登录凭证
- 明确写入才会修改记录；余额覆盖和不确定目标需要确认
- API 与 Skill 文档公开，便于 Agent 检查请求结构

完整指令见
[`skills/wealthinsight-agent/SKILL.md`](skills/wealthinsight-agent/SKILL.md)。

## License

[MIT](LICENSE)
