[CmdletBinding()]
param(
    [ValidateSet('deepseek-harness', 'antigravity')]
    [string[]]$Skill = @('deepseek-harness', 'antigravity')
)

$ErrorActionPreference = 'Stop'
$base = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
$dest = Join-Path $base 'skills'
New-Item -ItemType Directory -Path $dest -Force | Out-Null

foreach ($name in $Skill) {
    $target = Join-Path $dest $name
    if (Test-Path -LiteralPath $target) {
        Write-Warning "Skipped existing skill at $target"
        continue
    }
    $source = Join-Path $PSScriptRoot "skills/$name"
    $files = @('SKILL.md', 'agents/openai.yaml')
    if ($name -eq 'antigravity') {
        $files += 'scripts/agy.py'
    } else {
        $files += @('scripts/ask.py', 'scripts/headless.yml')
    }
    foreach ($file in $files) {
        if (-not (Test-Path -LiteralPath (Join-Path $source $file) -PathType Leaf)) {
            throw "Missing $name/$file"
        }
    }
    New-Item -ItemType Directory -Path $target | Out-Null
    foreach ($sub in 'scripts', 'agents') {
        New-Item -ItemType Directory -Path (Join-Path $target $sub) | Out-Null
    }
    foreach ($file in $files) {
        Copy-Item -LiteralPath (Join-Path $source $file) -Destination (Join-Path $target $file)
    }
    Write-Output "Installed $name at $target"
}
