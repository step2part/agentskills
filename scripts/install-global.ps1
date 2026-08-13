[CmdletBinding(SupportsShouldProcess)]
param(
    [string]$RepositoryRoot = (Split-Path -Parent $PSScriptRoot),
    [switch]$Force
)

$ErrorActionPreference = 'Stop'

function Move-ToBackup {
    param([Parameter(Mandatory)][string]$Path)

    $timestamp = Get-Date -Format 'yyyyMMdd-HHmmss'
    $backup = "$Path.backup-$timestamp"
    Move-Item -LiteralPath $Path -Destination $backup
    Write-Host "Bestehendes Ziel gesichert: $backup"
}

$repository = (Resolve-Path -LiteralPath $RepositoryRoot).Path
$skillSource = Join-Path $repository 'skills\maschinenrichtlinie'
$agentSource = Join-Path $repository 'agents\maschinenrichtlinie-agent\maschinenrichtlinie.toml'

if (-not (Test-Path -LiteralPath (Join-Path $skillSource 'SKILL.md') -PathType Leaf)) {
    throw "Skill-Quelle fehlt: $skillSource"
}
if (-not (Test-Path -LiteralPath $agentSource -PathType Leaf)) {
    throw "Agent-Quelle fehlt: $agentSource"
}

$skillRoot = Join-Path $env:USERPROFILE '.agents\skills'
$agentRoot = Join-Path $env:USERPROFILE '.codex\agents'
$skillTarget = Join-Path $skillRoot 'maschinenrichtlinie'
$agentTarget = Join-Path $agentRoot 'maschinenrichtlinie.toml'

New-Item -ItemType Directory -Force -Path $skillRoot | Out-Null
New-Item -ItemType Directory -Force -Path $agentRoot | Out-Null

if (Test-Path -LiteralPath $skillTarget) {
    $existing = Get-Item -LiteralPath $skillTarget -Force
    $existingTarget = @($existing.Target) -join ','
    if ($existing.LinkType -eq 'Junction' -and $existingTarget -eq $skillSource) {
        Write-Host "Skill ist bereits korrekt verknüpft: $skillTarget"
    }
    elseif (-not $Force) {
        throw "Skill-Ziel existiert bereits. Mit -Force wird es vorher gesichert: $skillTarget"
    }
    elseif ($PSCmdlet.ShouldProcess($skillTarget, 'Bestehendes Ziel sichern und Junction neu erstellen')) {
        Move-ToBackup -Path $skillTarget
        New-Item -ItemType Junction -Path $skillTarget -Target $skillSource | Out-Null
    }
}
elseif ($PSCmdlet.ShouldProcess($skillTarget, "Junction zu $skillSource erstellen")) {
    New-Item -ItemType Junction -Path $skillTarget -Target $skillSource | Out-Null
}

$copyAgent = $true
if (Test-Path -LiteralPath $agentTarget -PathType Leaf) {
    $sourceHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $agentSource).Hash
    $targetHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $agentTarget).Hash
    if ($sourceHash -eq $targetHash) {
        $copyAgent = $false
        Write-Host "Agent ist bereits aktuell: $agentTarget"
    }
    elseif (-not $Force) {
        throw "Agent-Ziel existiert mit anderem Inhalt. Mit -Force wird es vorher gesichert: $agentTarget"
    }
    elseif ($PSCmdlet.ShouldProcess($agentTarget, 'Bestehendes Agent-Profil sichern')) {
        Move-ToBackup -Path $agentTarget
    }
}

if ($copyAgent -and $PSCmdlet.ShouldProcess($agentTarget, "Agent-Profil aus $agentSource kopieren")) {
    Copy-Item -LiteralPath $agentSource -Destination $agentTarget
}

Write-Host ''
Write-Host 'Globale Codex-Bereitstellung abgeschlossen.'
Write-Host 'Skill:  $maschinenrichtlinie'
Write-Host 'Agent:  maschinenrichtlinie'
Write-Host 'Falls beides nicht sofort erscheint, Codex neu starten oder einen neuen Thread öffnen.'
