[CmdletBinding(SupportsShouldProcess)]
param(
    [string]$RepositoryRoot = (Split-Path -Parent $PSScriptRoot)
)

$ErrorActionPreference = 'Stop'
$repository = (Resolve-Path -LiteralPath $RepositoryRoot).Path
$source = Join-Path $repository 'skills\maschinenrichtlinie'
$destination = Join-Path $repository 'plugins\maschinenrichtlinie\skills\maschinenrichtlinie'

$files = @(
    'SKILL.md',
    'agents\openai.yaml',
    'references\roboman-baseline.md'
)

foreach ($relative in $files) {
    $sourceFile = Join-Path $source $relative
    $destinationFile = Join-Path $destination $relative
    if (-not (Test-Path -LiteralPath $sourceFile -PathType Leaf)) {
        throw "Plugin-Quelldatei fehlt: $sourceFile"
    }
    $destinationParent = Split-Path -Parent $destinationFile
    New-Item -ItemType Directory -Force -Path $destinationParent | Out-Null
    if ($PSCmdlet.ShouldProcess($destinationFile, "Aus $sourceFile synchronisieren")) {
        Copy-Item -Force -LiteralPath $sourceFile -Destination $destinationFile
    }
}

Write-Host 'Plugin-Kopie von Maschinenrichtlinie ist synchron.'
