#!/usr/bin/env python3
"""
Converte skills do formato Agent Skills (YAML frontmatter + markdown)
para formato nativo do OpenCode.
"""
import os
import re
import sys
import yaml
from pathlib import Path


def parse_agent_skill(content: str) -> dict:
    """Extrai frontmatter YAML e corpo markdown."""
    match = re.match(r'^---\n(.*?)\n---\n(.*)$', content, re.DOTALL)
    if not match:
        raise ValueError("Frontmatter YAML não encontrado")
    frontmatter = yaml.safe_load(match.group(1))
    body = match.group(2).strip()
    return {"frontmatter": frontmatter, "body": body}


def extract_sections(body: str) -> dict:
    """Extrai seções do markdown por cabeçalhos ##."""
    sections = {}
    current_section = None
    current_content = []
    
    for line in body.split('\n'):
        if line.startswith('## '):
            if current_section:
                sections[current_section] = '\n'.join(current_content).strip()
            current_section = line[3:].strip()
            current_content = []
        elif current_section:
            current_content.append(line)
    
    if current_section:
        sections[current_section] = '\n'.join(current_content).strip()
    
    return sections


def extract_bullets(text: str) -> list:
    """Extrai bullets de um texto."""
    bullets = []
    for line in text.split('\n'):
        line = line.strip()
        if line.startswith('- ') or line.startswith('* '):
            bullets.append(line[2:].strip())
        elif line.startswith('-') or line.startswith('*'):
            bullets.append(line[1:].strip())
    return bullets


def extract_numbered(text: str) -> list:
    """Extrai itens numerados."""
    items = []
    for line in text.split('\n'):
        line = line.strip()
        match = re.match(r'^\d+\.\s+(.+)', line)
        if match:
            items.append(match.group(1).strip())
    return items


def get_when_use(sections: dict, skill_name: str) -> list:
    """Extrai 'Quando usar' de várias seções possíveis."""
    # Procura em seções conhecidas
    for key in ["Quando usar", "Quando Usar", "Uso", "Indicação", "Indicações"]:
        if key in sections:
            bullets = extract_bullets(sections[key])
            if bullets:
                return bullets
    
    # Fallback baseado no nome da skill
    fallbacks = {
        "fast-fix": ["PC lento, travando, sem espaço, dispositivo sumido, internet ruim, impressora com problema", "Check-up geral do computador"],
        "fast-fix-overview": ["Início de um diagnóstico fast-fix", "Usuário pergunta qual a configuração do PC"],
        "fast-fix-disk": ["Usuário diz que está sem espaço ou disco cheio", "Computador lento (pode ser disco)", "Parte do diagnóstico fast-fix completo"],
        "fast-fix-memory": ["Computador lento, travando ou ventoinha alta sem motivo", "Parte do diagnóstico fast-fix completo"],
        "fast-fix-initialize": ["Computador demora para ligar ou fica lento logo depois de ligar", "Usuário quer saber o que abre sozinho", "Parte do diagnóstico fast-fix completo"],
        "fast-fix-apps": ["Usuário quer limpar programas, liberar espaço ou não sabe o que está instalado", "Parte do diagnóstico fast-fix completo"],
        "fast-fix-power": ["Computador fica lento depois de um tempo de uso", "Esquenta muito, ventoinha faz barulho", "Fica lento só na bateria"],
        "fast-fix-security": ["Pop-ups, navegador estranho, lentidão sem explicação, suspeita de vírus", "Parte do diagnóstico fast-fix completo"],
        "fast-fix-network": ["Usuário reclama que internet está lenta, sites demoram a abrir, conexão cai", "Parte do diagnóstico fast-fix completo"],
        "fast-fix-drivers": ["Usuário relata que alguma peça ou acessório parou de funcionar", "Parte do diagnóstico fast-fix completo"],
        "fast-fix-printer": ["Usuário quer configurar impressora ou reclama que não consegue imprimir", "Parte do diagnóstico fast-fix completo"],
        "fast-fix-backup": ["Obrigatório antes de qualquer ação da Fase 2 das skills fast-fix", "Usuário pergunta se tem backup"],
        "fast-fix-undo": ["Usuário pede para desfazer, reverter ou voltar como estava", "Algo parou de funcionar depois do fast-fix"],
    }
    return fallbacks.get(skill_name, ["Uso geral"])


def get_tools(sections: dict, skill_name: str) -> list:
    """Extrai ferramentas."""
    for key in ["Ferramentas", "Tools", "Comandos", "Comandos usados"]:
        if key in sections:
            bullets = extract_bullets(sections[key])
            if bullets:
                return bullets
    
    # Fallback
    return ["bash (comandos do sistema para diagnóstico e ação)"]


def get_examples(sections: dict, skill_name: str) -> list:
    """Extrai exemplos de prompts."""
    for key in ["Exemplos", "Exemplos de prompts", "Exemplos de uso", "Como usar"]:
        if key in sections:
            bullets = extract_bullets(sections[key])
            if bullets:
                return bullets
    
    # Fallback
    cmd = skill_name.replace("fast-fix-", "")
    if cmd == "fix":
        cmd = "fix"
    return [f'"/{skill_name}"', f'"diagnostica {cmd}"']


def get_guardrails(sections: dict, skill_name: str) -> list:
    """Extrai guardrails/convenções."""
    for key in ["Regras inegociáveis", "Regras", "Guardrails", "Convenções", "Convenções e guardrails", "Regras e convenções"]:
        if key in sections:
            content = sections[key]
            # Tenta extrair bullets
            bullets = extract_bullets(content)
            if bullets:
                return bullets
            # Tenta extrair itens numerados
            numbered = extract_numbered(content)
            if numbered:
                return numbered
            # Se não tem bullets nem numerados, usa o texto todo
            return [content[:500] + "..." if len(content) > 500 else content]
    
    # Fallback padrão
    return [
        "Fase 1 é somente leitura — nada é alterado antes do relatório",
        "Confirmação item a item antes de qualquer ação na Fase 2",
        "fast-fix-backup obrigatório antes da primeira alteração",
        "Caminhos proibidos: C:\\Windows, C:\\Program Files, /System, /usr, /bin, /sbin, /boot, /etc, /Library raiz",
        "Toda ação vira log em ~/fast-fix/logs/AAAA-MM-DD.jsonl",
        "Admin/sudo: explicar em uma frase por que é necessário",
        "Sem admin: só o que é do usuário; resto vira pendência"
    ]


def convert_to_opencode(name: str, parsed: dict) -> str:
    """Converte para formato OpenCode."""
    fm = parsed["frontmatter"]
    sections = extract_sections(parsed["body"])
    
    out = [f"# Skill: {name}"]
    
    # Descrição (do frontmatter)
    desc = fm.get("description", "")
    if desc:
        out.append(desc)
        out.append("")
    
    # Quando usar
    out.append("## Quando usar")
    for item in get_when_use(sections, name):
        out.append(f"- {item}")
    out.append("")
    
    # Ferramentas
    out.append("## Ferramentas")
    for tool in get_tools(sections, name):
        out.append(f"- {tool}")
    out.append("")
    
    # Exemplos de prompts
    out.append("## Exemplos de prompts")
    for ex in get_examples(sections, name):
        out.append(f'- {ex}')
    out.append("")
    
    # Guardrails / Convenções
    out.append("## Guardrails / Convenções")
    for g in get_guardrails(sections, name):
        out.append(f"- {g}")
    
    return '\n'.join(out)


def main():
    if len(sys.argv) != 3:
        print("Uso: convert_to_opencode.py <input_dir> <output_dir>")
        sys.exit(1)
    
    input_dir = Path(sys.argv[1])
    output_dir = Path(sys.argv[2])
    output_dir.mkdir(parents=True, exist_ok=True)
    
    for skill_dir in sorted(input_dir.glob("fast-fix*")):
        if not skill_dir.is_dir():
            continue
        skill_name = skill_dir.name
        skill_file = skill_dir / "SKILL.md"
        if not skill_file.exists():
            continue
        
        content = skill_file.read_text(encoding="utf-8")
        try:
            parsed = parse_agent_skill(content)
            opencode_content = convert_to_opencode(skill_name, parsed)
            output_file = output_dir / f"{skill_name}.md"
            output_file.write_text(opencode_content, encoding="utf-8")
            print(f"Convertido: {skill_name}")
        except Exception as e:
            print(f"Erro ao converter {skill_name}: {e}", file=sys.stderr)


if __name__ == "__main__":
    main()