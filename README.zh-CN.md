# WealthInsight Agent Skill

[English](README.md) · [日本語](README.ja.md) · [Español](README.es.md)

让 OpenAI Codex、Claude Code 等 AI Agent 在用户说“帮我记账”“记录这笔开销”或
“录入这次基金买入”时，连接到 [WealthInsight（资产观察）](https://getwealthinsight.com)
并安全地记录个人财务数据。

## 为什么使用

- 直接对 Agent 说“记录今天 35 元午餐”，无需打开表单
- 统一记录收入、开销、账户余额和投资操作
- 新用户可让 Agent 主导申请账户并创建最小权限 Token
- 只使用细粒度 `wiag_` 凭证，不共享密码或浏览器会话
- 支持中文、英语、日语、西班牙语等自然语言意图

Skill 只负责记录财务事件，不会执行付款、银行转账或真实证券交易。

## 安装

在 OpenAI Codex 中说：

```text
Install the wealthinsight-agent skill from
https://github.com/StupidHod/wealthinsight-agent-skill/tree/main/skills/wealthinsight-agent
```

Claude Code 用户可将 `skills/wealthinsight-agent` 复制到：

```text
~/.claude/skills/wealthinsight-agent
```

## 开始使用

已有账户：

```text
用 $wealthinsight-agent 帮我记录今天 35 元午餐。
```

新用户：

```text
用 $wealthinsight-agent 帮我申请一个记账账户，然后记录第一笔开销。
```

申请账户时，Agent 会先征得同意，向用户控制的邮箱发送官方验证码并等待用户取回；
验证成功后创建短期、最小权限的 `wiag_` Token。Agent 不能绕过邮箱验证。

仓库内置注册工具会在本地生成账户密码，将密码和 Token 写入权限为 `0600` 的凭证文件，
全程不在输出中显示秘密。每次关键写入后，Skill 都会给出对应的 WealthInsight 页面，
方便用户亲自查看、修改、导入或管理数据。用户可随时前往
[Agent Access](https://getwealthinsight.com/pages/agent-access.html) 修改权限或撤销 Token。

## 安全设计

- 发送验证码和注册前必须获得用户明确同意
- 密码通过本地秘密输入提供，不粘贴到聊天中
- 创建 Agent Token 后立即丢弃临时注册会话
- 资产、交易、开销和证券权限相互独立
- API 和 Skill 指令完全公开、可审计

查看完整的 [Skill 指令](skills/wealthinsight-agent/SKILL.md) 和
[Agent 注册流程](skills/wealthinsight-agent/references/account-enrollment.md)。网站管理入口见
[在 WealthInsight 管理数据](skills/wealthinsight-agent/references/manage-on-website.md)。

## 许可证

[MIT](LICENSE)
