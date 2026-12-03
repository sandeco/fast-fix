#!/usr/bin/env bash
# fast-fix — instala as skills para Claude Code, Codex, Antigravity e OpenCode (macOS e Linux)
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
SRC="$SCRIPT_DIR/.agents/skills"
CONVERTER="$SCRIPT_DIR/convert_to_opencode.py"

if [ ! -d "$SRC" ]; then
  echo "Pasta .agents/skills não encontrada ao lado deste script." >&2
  exit 1
fi

# Destinos que usam formato Agent Skills (copia direta)
DESTS_AGENT_SKILLS=(
  "$HOME/.claude/skills"          # Claude Code
  "$HOME/.agents/skills"          # Codex
  "$HOME/.gemini/config/skills"   # Antigravity
)

# Destino OpenCode (precisa converter formato)
OPENCODE_DEST="$HOME/.config/opencode/skills"

# Instala para agentes que usam Agent Skills
for dest in "${DESTS_AGENT_SKILLS[@]}"; do
  mkdir -p "$dest"
  for skill in "$SRC"/fast-fix*; do
    name="$(basename "$skill")"
    rm -rf "$dest/$name"
    cp -R "$skill" "$dest/$name"
  done
  echo "Instalado em $dest"
done

# Instala para OpenCode (converte formato)
if command -v python3 >/dev/null 2>&1 && [ -f "$CONVERTER" ]; then
  mkdir -p "$OPENCODE_DEST"
  python3 "$CONVERTER" "$SRC" "$OPENCODE_DEST"
  echo "Instalado em $OPENCODE_DEST (formato OpenCode nativo)"
else
  echo "Aviso: python3 ou conversor não encontrado. OpenCode não instalado." >&2
fi

# Pastas de trabalho do fast-fix
mkdir -p "$HOME/fast-fix/logs" "$HOME/fast-fix/backup" "$HOME/fast-fix/relatorios"

echo
echo "Pronto. Reinicie o agente e chame:"
echo "  Claude Code e Antigravity: /fast-fix"
echo "  Codex: \$fast-fix"
echo "  OpenCode: /fast-fix (requer reinício completo do OpenCode)"