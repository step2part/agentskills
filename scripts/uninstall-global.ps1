[CmdletBinding(SupportsShouldProcess)]
param(
    [string]$RepositoryRoot = (Split-Path -Parent $PSScriptRoot),
    [switch]$Force
)

$ErrorActionPreference = 'Stop'
$repository = (Resolve-Path -LiteralPath $RepositoryRoot).Path
$skillSource = Join-Path $repository 'skills\maschinenrichtlinie'
$agentSource = Join-Path $repository 'agents\maschinenrichtlinie-agent\maschinenrichtlinie.toml'
$skillTarget = Join-Path $env:USERPROFILE '.agents\skills\maschinenrichtlinie'
$agentTarget = Join-Path $env:USERPROFILE '.codex\agents\maschinenrichtlinie.toml'

if (Test-Path -LiteralPath $skillTarget) {
    $existing = Get-Item -LiteralPath $skillTarget -Force
    $existingTarget = @($existing.Target) -join ','
    if (-not $Force -and ($existing.LinkType -ne 'Junction' -or $existingTarget -ne $skillSource)) {
        throw "Skill-Ziel gehört nicht eindeutig zu diesem Repository: $skillTarget"
    }
    if ($PSCmdlet.ShouldProcess($skillTarget, 'Globale Skill-Junction entfernen')) {
        [System.IO.Directory]::Delete($skillTarget)
    }
}

if (Test-Path -LiteralPath $agentTarget -PathType Leaf) {
    if (-not $Force) {
        $sourceHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $agentSource).Hash
        $targetHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $agentTarget).Hash
        if ($sourceHash -ne $targetHash) {
            throw "Globales Agent-Profil wurde lokal geändert: $agentTarget"
        }
    }
    if ($PSCmdlet.ShouldProcess($agentTarget, 'Globales Agent-Profil entfernen')) {
        Remove-Item -LiteralPath $agentTarget
    }
}

Write-Host 'Globale Bereitstellung von Maschinenrichtlinie wurde entfernt.'
