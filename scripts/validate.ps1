param([string]$Root = "")
$ErrorActionPreference = "Stop"
$repoRoot = if ($Root) { $Root } else { (Resolve-Path (Join-Path $PSScriptRoot "..")) }
python -m skillrepo --root $repoRoot validate
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
