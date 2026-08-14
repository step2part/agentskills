[CmdletBinding(SupportsShouldProcess)]
param(
    [string]$RepositoryRoot = (Split-Path -Parent $PSScriptRoot),
    [string]$SourceRoot = (Join-Path $env:USERPROFILE '.codex\skills'),
    [string]$AgentsRoot = (Join-Path $env:USERPROFILE '.agents\skills'),
    [switch]$Force,
    [switch]$Publish,
    [switch]$AllowPotentialSecrets,
    [string]$CommitMessage = 'Import local Codex skills into central repository'
)

$ErrorActionPreference = 'Stop'

function Get-NormalizedPath {
    param([Parameter(Mandatory)][string]$Path)

    return [System.IO.Path]::GetFullPath($Path).TrimEnd('\')
}

function Test-PathInside {
    param(
        [Parameter(Mandatory)][string]$Path,
        [Parameter(Mandatory)][string]$Parent
    )

    $normalizedPath = Get-NormalizedPath -Path $Path
    $normalizedParent = Get-NormalizedPath -Path $Parent
    return $normalizedPath.StartsWith("$normalizedParent\", [System.StringComparison]::OrdinalIgnoreCase)
}

function Get-DirectoryDigest {
    param([Parameter(Mandatory)][string]$Path)

    $root = Get-NormalizedPath -Path $Path
    $lines = foreach ($file in Get-ChildItem -LiteralPath $root -File -Recurse -Force | Sort-Object FullName) {
        $relative = $file.FullName.Substring($root.Length).TrimStart('\').Replace('\', '/')
        $hash = (Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash
        "$relative`t$hash"
    }
    $payload = [System.Text.Encoding]::UTF8.GetBytes(($lines -join "`n"))
    $sha = [System.Security.Cryptography.SHA256]::Create()
    try {
        return ([System.BitConverter]::ToString($sha.ComputeHash($payload))).Replace('-', '')
    }
    finally {
        $sha.Dispose()
    }
}

function Test-SkillForSecrets {
    param([Parameter(Mandatory)][string]$Path)

    $blockedNames = @('.env', '.npmrc', 'credentials', 'credentials.json', 'id_rsa', 'id_ed25519', 'secrets.json')
    $blockedExtensions = @('.key', '.pem', '.pfx', '.p12', '.kdbx', '.ppk')
    $textExtensions = @('.md', '.txt', '.json', '.yaml', '.yml', '.toml', '.ps1', '.py', '.js', '.ts', '.ini', '.cfg', '.xml')
    $secretPattern = '(?i)(-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----|github_pat_[A-Za-z0-9_]{20,}|ghp_[A-Za-z0-9]{20,}|sk-(proj-)?[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16})'
    $findings = New-Object System.Collections.Generic.List[string]

    foreach ($file in Get-ChildItem -LiteralPath $Path -File -Recurse -Force) {
        if ($blockedNames -contains $file.Name.ToLowerInvariant() -or $blockedExtensions -contains $file.Extension.ToLowerInvariant()) {
            $findings.Add($file.FullName)
            continue
        }
        if ($textExtensions -contains $file.Extension.ToLowerInvariant()) {
            $content = Get-Content -LiteralPath $file.FullName -Raw -ErrorAction Stop
            if ($content -match $secretPattern) {
                $findings.Add($file.FullName)
            }
        }
    }

    return $findings
}

function Get-UnsafeReparsePoints {
    param([Parameter(Mandatory)][string]$Path)

    return @(
        Get-ChildItem -LiteralPath $Path -Recurse -Force |
            Where-Object { ($_.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0 } |
            ForEach-Object { $_.FullName }
    )
}

function Move-ToBackup {
    param(
        [Parameter(Mandatory)][string]$Path,
        [Parameter(Mandatory)][string]$BackupRoot,
        [Parameter(Mandatory)][string]$Category
    )

    $categoryRoot = Join-Path $BackupRoot $Category
    New-Item -ItemType Directory -Force -Path $categoryRoot | Out-Null
    $leaf = Split-Path -Leaf $Path
    $destination = Join-Path $categoryRoot $leaf
    $counter = 1
    while (Test-Path -LiteralPath $destination) {
        $destination = Join-Path $categoryRoot "$leaf-$counter"
        $counter++
    }
    Move-Item -LiteralPath $Path -Destination $destination
    Write-Host "Gesichert: $Path -> $destination"
}

function Ensure-Junction {
    param(
        [Parameter(Mandatory)][string]$LinkPath,
        [Parameter(Mandatory)][string]$TargetPath,
        [Parameter(Mandatory)][string]$BackupRoot,
        [Parameter(Mandatory)][string]$BackupCategory,
        [switch]$Replace
    )

    $target = Get-NormalizedPath -Path $TargetPath
    if (Test-Path -LiteralPath $LinkPath) {
        $existing = Get-Item -LiteralPath $LinkPath -Force
        $existingTarget = @($existing.Target) -join ','
        if ($existing.LinkType -eq 'Junction' -and $existingTarget -and
            (Get-NormalizedPath -Path $existingTarget) -eq $target) {
            Write-Host "Bereits korrekt verknuepft: $LinkPath"
            return
        }
        if (-not $Replace) {
            throw "Ziel existiert bereits und ist keine passende Junction: $LinkPath. Erneut mit -Force ausfuehren."
        }
        if ($PSCmdlet.ShouldProcess($LinkPath, 'Bestehendes Ziel sichern')) {
            Move-ToBackup -Path $LinkPath -BackupRoot $BackupRoot -Category $BackupCategory
        }
    }

    $parent = Split-Path -Parent $LinkPath
    if ($PSCmdlet.ShouldProcess($parent, 'Zielverzeichnis anlegen')) {
        New-Item -ItemType Directory -Force -Path $parent | Out-Null
    }
    if ($PSCmdlet.ShouldProcess($LinkPath, "Junction zu $target erstellen")) {
        New-Item -ItemType Junction -Path $LinkPath -Target $target | Out-Null
        Write-Host "Verknuepft: $LinkPath -> $target"
    }
}

$repository = Get-NormalizedPath -Path (Resolve-Path -LiteralPath $RepositoryRoot).Path
$repositorySkills = Join-Path $repository 'skills'
$codexSkills = Get-NormalizedPath -Path $SourceRoot
$agentsSkills = Get-NormalizedPath -Path $AgentsRoot
$timestamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$backupRoot = Join-Path $env:USERPROFILE ".agents\skill-migration-backups\$timestamp"
$excludedNames = @('.system', 'system', 'oai', 'builtins', 'plugins', 'cache', 'remote-skills')

if (-not (Test-Path -LiteralPath (Join-Path $repository '.git'))) {
    throw "RepositoryRoot ist keine Git-Arbeitskopie: $repository"
}
if (-not (Test-Path -LiteralPath $repositorySkills -PathType Container)) {
    throw "Skills-Ordner fehlt im Repository: $repositorySkills"
}
if (-not (Test-Path -LiteralPath $codexSkills -PathType Container)) {
    throw "Codex-Skillordner fehlt: $codexSkills"
}
if ((Get-NormalizedPath -Path $codexSkills) -eq (Get-NormalizedPath -Path $repositorySkills)) {
    throw 'Quellordner und Repository-Skillordner duerfen nicht identisch sein.'
}

$gitStatus = @(& git -C $repository status --porcelain)
if ($LASTEXITCODE -ne 0) {
    throw 'Git-Status konnte nicht gelesen werden.'
}
if ($gitStatus.Count -gt 0) {
    throw 'Das Repository enthaelt lokale Aenderungen. Bitte zuerst committen oder sichern.'
}

$candidates = @(
    Get-ChildItem -LiteralPath $codexSkills -Directory -Force |
        Where-Object {
            $excludedNames -notcontains $_.Name.ToLowerInvariant() -and
            (Test-Path -LiteralPath (Join-Path $_.FullName 'SKILL.md') -PathType Leaf)
        } |
        Sort-Object Name
)

if ($candidates.Count -eq 0) {
    Write-Host "Keine importierbaren direkten Skillordner unter $codexSkills gefunden."
}

foreach ($candidate in $candidates) {
    if (($candidate.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0) {
        Write-Warning "Bestehende Verknuepfung wird nicht importiert: $($candidate.FullName)"
        continue
    }

    $findings = @(Test-SkillForSecrets -Path $candidate.FullName)
    if ($findings.Count -gt 0 -and -not $AllowPotentialSecrets) {
        throw "Moegliche Geheimnisse im Skill '$($candidate.Name)' gefunden:`n$($findings -join "`n")`nBereinigen oder bewusst mit -AllowPotentialSecrets fortfahren."
    }

    $unsafeLinks = @(Get-UnsafeReparsePoints -Path $candidate.FullName)
    if ($unsafeLinks.Count -gt 0) {
        throw "Verzeichnisverknuepfungen innerhalb des Skills '$($candidate.Name)' sind nicht zulaessig:`n$($unsafeLinks -join "`n")"
    }

    $repositoryTarget = Join-Path $repositorySkills $candidate.Name
    if (-not (Test-PathInside -Path $repositoryTarget -Parent $repositorySkills)) {
        throw "Ungueltiger Zielpfad: $repositoryTarget"
    }

    $copyRequired = $true
    if (Test-Path -LiteralPath $repositoryTarget -PathType Container) {
        $sourceDigest = Get-DirectoryDigest -Path $candidate.FullName
        $targetDigest = Get-DirectoryDigest -Path $repositoryTarget
        if ($sourceDigest -eq $targetDigest) {
            $copyRequired = $false
            Write-Host "Repository-Skill ist bereits identisch: $($candidate.Name)"
        }
        elseif (-not $Force) {
            throw "Repository enthaelt bereits einen abweichenden Skill '$($candidate.Name)'. Erneut mit -Force ausfuehren; die vorhandene Version wird vorher gesichert."
        }
        elseif ($PSCmdlet.ShouldProcess($repositoryTarget, 'Abweichenden Repository-Skill sichern')) {
            Move-ToBackup -Path $repositoryTarget -BackupRoot $backupRoot -Category 'repository'
        }
    }

    if ($copyRequired -and $PSCmdlet.ShouldProcess($candidate.FullName, "Skill nach $repositoryTarget kopieren")) {
        Copy-Item -LiteralPath $candidate.FullName -Destination $repositoryTarget -Recurse -Force
        Write-Host "Importiert: $($candidate.Name)"
    }
}

$repositorySkillDirectories = @(
    Get-ChildItem -LiteralPath $repositorySkills -Directory -Force |
        Where-Object { Test-Path -LiteralPath (Join-Path $_.FullName 'SKILL.md') -PathType Leaf } |
        Sort-Object Name
)

foreach ($skill in $repositorySkillDirectories) {
    $unsafeLinks = @(Get-UnsafeReparsePoints -Path $skill.FullName)
    if ($unsafeLinks.Count -gt 0) {
        throw "Repository-Skill '$($skill.Name)' enthaelt unzulaessige Verzeichnisverknuepfungen:`n$($unsafeLinks -join "`n")"
    }

    $codexLink = Join-Path $codexSkills $skill.Name
    $agentsLink = Join-Path $agentsSkills $skill.Name
    Ensure-Junction -LinkPath $codexLink -TargetPath $skill.FullName -BackupRoot $backupRoot -BackupCategory 'codex-skills' -Replace:$Force
    Ensure-Junction -LinkPath $agentsLink -TargetPath $skill.FullName -BackupRoot $backupRoot -BackupCategory 'agents-skills' -Replace:$Force
}

if ($Publish -and $PSCmdlet.ShouldProcess($repository, 'Importierte Skills committen und zu GitHub pushen')) {
    & git -C $repository add -- skills
    if ($LASTEXITCODE -ne 0) { throw 'git add ist fehlgeschlagen.' }

    & git -C $repository diff --cached --quiet
    $hasStagedChanges = $LASTEXITCODE -eq 1
    if ($LASTEXITCODE -gt 1) { throw 'Git-Diff konnte nicht geprueft werden.' }

    if ($hasStagedChanges) {
        & git -C $repository commit -m $CommitMessage
        if ($LASTEXITCODE -ne 0) { throw 'Git-Commit ist fehlgeschlagen.' }
        & git -C $repository push origin HEAD
        if ($LASTEXITCODE -ne 0) { throw 'Git-Push ist fehlgeschlagen.' }
    }
    else {
        Write-Host 'Keine neuen Skill-Inhalte fuer GitHub vorhanden.'
    }
}

Write-Host ''
Write-Host 'Migration abgeschlossen.'
Write-Host "Zentrale Skill-Quelle: $repositorySkills"
Write-Host "Codex-Verknuepfungen: $codexSkills"
Write-Host "Agent-Verknuepfungen: $agentsSkills"
if (Test-Path -LiteralPath $backupRoot) {
    Write-Host "Sicherungen: $backupRoot"
}
