# fast-fix — instala as skills para Claude Code, Codex, Antigravity e OpenCode (Windows)
# Uso: powershell -ExecutionPolicy Bypass -File .\install.ps1

$ErrorActionPreference = 'Stop'

$src = Join-Path $PSScriptRoot '.agents\skills'
$converter = Join-Path $PSScriptRoot 'convert_to_opencode.py'

if (-not (Test-Path $src)) {
    Write-Error 'Pasta .agents\skills não encontrada ao lado deste script.'
    exit 1
}

# Destinos que usam formato Agent Skills (copia direta)
$destsAgentSkills = @(
    (Join-Path $HOME '.claude\skills'),          # Claude Code
    (Join-Path $HOME '.agents\skills'),          # Codex
    (Join-Path $HOME '.gemini\config\skills')    # Antigravity
)

foreach ($dest in $destsAgentSkills) {
    New-Item -ItemType Directory -Force -Path $dest | Out-Null
    Get-ChildItem $src -Directory -Filter 'fast-fix*' | ForEach-Object {
        $target = Join-Path $dest $_.Name
        if (Test-Path $target) { Remove-Item $target -Recurse -Force }
        Copy-Item $_.FullName $target -Recurse
    }
    Write-Host "Instalado em $dest"
}

# Destino OpenCode (precisa converter formato)
$opencodeDest = Join-Path $HOME '.config\opencode\skills'
if (Test-Path (Join-Path $env:LOCALAPPDATA 'Programs\Python\Python3*') -or (Get-Command python3 -ErrorAction SilentlyContinue) -or (Get-Command python -ErrorAction SilentlyContinue)) {
    if (Test-Path $converter) {
        New-Item -ItemType Directory -Force -Path $opencodeDest | Out-Null
        $python = if (Get-Command python3 -ErrorAction SilentlyContinue) { 'python3' } else { 'python' }
        & $python $converter $src $opencodeDest
        Write-Host "Instalado em $opencodeDest (formato OpenCode nativo)"
    } else {
        Write-Warning "Conversor não encontrado. OpenCode não instalado."
    }
} else {
    Write-Warning "Python não encontrado. OpenCode não instalado."
}

# Pastas de trabalho do fast-fix
foreach ($sub in 'logs', 'backup', 'relatorios') {
    New-Item -ItemType Directory -Force -Path (Join-Path $HOME "fast-fix\$sub") | Out-Null
}

Write-Host ''
Write-Host 'Pronto. Reinicie o agente e chame:'
Write-Host '  Claude Code e Antigravity: /fast-fix'
Write-Host '  Codex: $fast-fix'
Write-Host '  OpenCode: /fast-fix (requer reinício completo do OpenCode)'