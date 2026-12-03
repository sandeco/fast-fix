# fast-fix

Skills para diagnosticar e otimizar computadores lentos ou com problemas, em Windows, macOS e Linux. Funcionam no **Claude Code**, **Codex**, **Antigravity** e **OpenCode**, pelo padrão aberto [Agent Skills](https://agentskills.io/specification).

O agente primeiro só **lê** o computador, gera um relatório com nota de saúde e um plano de ação, e só **altera** o que você aprovar, item por item. Antes de qualquer mudança cria um ponto de restauração, e tudo pode ser desfeito com `fast-fix-undo`.

## Instalação

**Windows** (PowerShell, na pasta do projeto):

```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

**macOS e Linux:**

```bash
bash install.sh
```

O instalador copia as skills para as pastas globais de cada agente:

| Agente | Pasta | Formato |
|---|---|---|
| Claude Code | `~/.claude/skills/` | Agent Skills |
| Codex | `~/.agents/skills/` | Agent Skills |
| Antigravity | `~/.gemini/config/skills/` | Agent Skills |
| **OpenCode** | `~/.config/opencode/skills/` | **OpenCode nativo** |

> **OpenCode:** requer **reinício completo** do OpenCode (fechar e reabrir o app/terminal). O comando `/reload` não carrega novas skills.

Reinicie o agente depois de instalar.

## Como usar

| Comando (Claude Code, Antigravity, OpenCode) | Codex | O que faz |
|---|---|---|
| `/fast-fix` | `$fast-fix` | Diagnóstico completo, relatório e plano de ação |
| `/fast-fix-overview` | `$fast-fix-overview` | Perfil do hardware e saúde geral |
| `/fast-fix-disk` | `$fast-fix-disk` | Espaço, saúde do disco e limpeza |
| `/fast-fix-memory` | `$fast-fix-memory` | RAM, CPU e processos pesados ou suspeitos |
| `/fast-fix-initialize` | `$fast-fix-initialize` | Programas que iniciam com o sistema |
| `/fast-fix-drivers` | `$fast-fix-drivers` | Dispositivo sumido ou driver com erro |
| `/fast-fix-printer` | `$fast-fix-printer` | Instalar impressora e destravar fila |
| `/fast-fix-network` | `$fast-fix-network` | Wi-Fi, DNS, latência e velocidade |
| `/fast-fix-security` | `$fast-fix-security` | Antivírus, firewall, extensões |
| `/fast-fix-backup` | `$fast-fix-backup` | Verifica backup e cria ponto de restauração |
| `/fast-fix-power` | `$fast-fix-power` | Plano de energia e superaquecimento |
| `/fast-fix-apps` | `$fast-fix-apps` | Bloatware e programas sem uso |
| `/fast-fix-undo` | `$fast-fix-undo` | Desfaz ações registradas no log |

Para só ver o relatório, sem nenhuma alteração: `/fast-fix report-only`.

No Codex, as skills também aparecem no menu `/skills`. No Claude Code, Codex e OpenCode, a `fast-fix-undo` só roda quando chamada pelo nome.

## Onde ficam os arquivos

```
~/fast-fix/
  logs/        # o que foi feito, com o comando para desfazer
  backup/      # cópias de registro, configurações e drivers
  relatorios/  # relatório em Markdown e HTML
```

## Estrutura do repositório

```
fast-fix/
  .agents/skills/           # as 13 skills (fonte única, formato Agent Skills)
  convert_to_opencode.py    # conversor Agent Skills → OpenCode nativo
  AGENTS.md                 # regras de segurança para Codex e Antigravity
  CLAUDE.md                 # aponta para AGENTS.md (Claude Code)
  install.ps1               # instalador Windows
  install.sh                # instalador macOS e Linux
```

## Desenvolvimento

As skills ficam em `.agents/skills/` no formato [Agent Skills](https://agentskills.io/specification) (YAML frontmatter + markdown). O instalador converte automaticamente para o formato nativo do OpenCode ao instalar.

Para testar a conversão localmente:

```bash
python3 convert_to_opencode.py .agents/skills /tmp/opencode-test
```