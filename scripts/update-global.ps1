[CmdletBinding(SupportsShouldProcess)]
param(
    [string]$RepositoryRoot = (Split-Path -Parent $PSScriptRoot),
    [switch]$SkipGitPull
)

$ErrorActionPreference = 'Stop'
$repository = (Resolve-Path -LiteralPath $RepositoryRoot).Path

if (-not $SkipGitPull) {
    $status = @(& git -C $repository status --porcelain)
    if ($LASTEXITCODE -ne 0) {
        throw 'Git-Status konnte nicht gelesen werden.'
    }
    if ($status.Count -gt 0) {
        throw 'Das zentrale Repository enthält lokale Änderungen. Update abgebrochen, damit nichts überschrieben wird.'
    }
    if ($PSCmdlet.ShouldProcess($repository, 'Git fast-forward Update ausführen')) {
        & git -C $repository pull --ff-only
        if ($LASTEXITCODE -ne 0) {
            throw 'git pull --ff-only ist fehlgeschlagen.'
        }
    }
}

& (Join-Path $PSScriptRoot 'install-global.ps1') -RepositoryRoot $repository -Force -WhatIf:$WhatIfPreference
