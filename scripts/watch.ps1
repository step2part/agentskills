param(
    [string]$Root = ""
)

$ErrorActionPreference = "Stop"
$repoRoot = if ($Root) { $Root } else { (Resolve-Path (Join-Path $PSScriptRoot "..")) }
Write-Host "Starte Skillrepo-Watcher in $repoRoot"
try {
    if ($Root) {
        python -m skillrepo --root $repoRoot watch
    } else {
        Push-Location $repoRoot
        try { python -m skillrepo watch } finally { Pop-Location }
    }
} catch {
    Write-Error "Watcher konnte nicht gestartet werden: $($_.Exception.Message)"
    exit 1
}
