# WealthInsight Agent Skill

[English](README.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md)

Una skill instalable para que OpenAI Codex, Claude Code y otros agentes de IA se conecten a
[WealthInsight](https://getwealthinsight.com) y registren gastos, ingresos, saldos y operaciones de
inversión de forma segura.

## Funciones

- Registra “12 € de almuerzo hoy” con una frase
- Reúne ingresos, gastos, saldos e inversiones en un solo libro
- Permite que un agente cree una cuenta nueva con verificación humana
- Usa tokens `wiag_` de privilegio mínimo, nunca la contraseña
- Reconoce solicitudes en español, inglés, chino, japonés y otros idiomas

La skill solo registra eventos financieros. No realiza pagos, transferencias ni órdenes bursátiles.

## Instalación

Pide a OpenAI Codex:

```text
Install the wealthinsight-agent skill from
https://github.com/StupidHod/wealthinsight-agent-skill/tree/main/skills/wealthinsight-agent
```

Para Claude Code, copia `skills/wealthinsight-agent` en:

```text
~/.claude/skills/wealthinsight-agent
```

## Ejemplos

```text
Usa $wealthinsight-agent para registrar un almuerzo de 12 € hoy.
```

```text
Usa $wealthinsight-agent para crear mi cuenta de contabilidad personal.
```

Para una cuenta nueva, el agente solicita consentimiento, envía el código oficial a un correo
controlado por el usuario y espera a que el usuario lo recupere. Solo entonces completa el registro
y crea un token `wiag_` temporal y de privilegio mínimo. No puede omitir la verificación por correo.

Consulta las [instrucciones de la skill](skills/wealthinsight-agent/SKILL.md) y el
[flujo de registro](skills/wealthinsight-agent/references/account-enrollment.md).
Después de cada registro importante, la skill enlaza la página correspondiente de WealthInsight
para que el usuario pueda revisar o editar sus datos. Los permisos del agente se pueden cambiar o
revocar en [Agent Access](https://getwealthinsight.com/pages/agent-access.html).

## Licencia

[MIT](LICENSE)
