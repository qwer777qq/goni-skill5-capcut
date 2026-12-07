[CmdletBinding()]
param(
    [ValidateSet('codex','claude')][string]$Target = 'codex',
    [string]$Destination = ''
)
$ErrorActionPreference = 'Stop'
function Get-SkillFileHash([string]$Path) {
    $stream = [IO.File]::OpenRead($Path)
    $hasher = [Security.Cryptography.SHA256]::Create()
    try { return [BitConverter]::ToString($hasher.ComputeHash($stream)) }
    finally { $hasher.Dispose(); $stream.Dispose() }
}
try {
    $sourcePath = Join-Path $PSScriptRoot 'skills/skill5-capcut'
    if (-not (Test-Path -LiteralPath (Join-Path $sourcePath 'SKILL.md'))) { throw 'Incomplete package: skills/skill5-capcut/SKILL.md missing.' }
    if ([string]::IsNullOrWhiteSpace($Destination)) {
        $userRoot = [Environment]::GetFolderPath('UserProfile')
        if ($Target -eq 'codex') {
            $configRoot = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $userRoot '.codex' }
        } else { $configRoot = Join-Path $userRoot '.claude' }
        $Destination = Join-Path $configRoot 'skills/skill5-capcut'
    }
    $resolvedDest = [IO.Path]::GetFullPath($Destination)
    $resolvedSource = [IO.Path]::GetFullPath($sourcePath)
    if ($resolvedDest -eq $resolvedSource -or $resolvedDest.StartsWith($resolvedSource + [IO.Path]::DirectorySeparatorChar, [StringComparison]::OrdinalIgnoreCase)) { throw 'Destination must be outside package source.' }
    if (Test-Path -LiteralPath $resolvedDest) {
        if (-not (Test-Path -LiteralPath (Join-Path $resolvedDest 'SKILL.md'))) { throw 'Destination exists but is not a skill folder. Choose another destination.' }
        $backupPath = $resolvedDest + '.backup-' + (Get-Date -Format 'yyyyMMdd-HHmmss-fff') + '-' + [guid]::NewGuid().ToString('N').Substring(0,6)
        Copy-Item -LiteralPath $resolvedDest -Destination $backupPath -Recurse
        Write-Host "Backup: $backupPath"
    }
    New-Item -ItemType Directory -Path $resolvedDest -Force | Out-Null
    $sourceFiles = @(Get-ChildItem -LiteralPath $sourcePath -File -Recurse | Where-Object { $_.Extension -ne '.pyc' -and $_.FullName -notmatch '[\\/]__pycache__[\\/]' })
    foreach ($item in $sourceFiles) {
        $relative = $item.FullName.Substring($resolvedSource.Length).TrimStart([char[]]'\/')
        $copied = Join-Path $resolvedDest $relative
        New-Item -ItemType Directory -Path (Split-Path -Parent $copied) -Force | Out-Null
        Copy-Item -LiteralPath $item.FullName -Destination $copied -Force
        if ((Get-SkillFileHash $item.FullName) -ne (Get-SkillFileHash $copied)) { throw "Copy verification failed: $relative" }
    }
    Write-Host "Installed and verified: $resolvedDest"
    Write-Host 'Open a NEW Codex/Claude Code chat and request skill5-capcut.'
    Write-Host 'This installs AI instructions, not a CapCut plugin. Read README.md for CapCut import.'
    exit 0
} catch {
    Write-Error $_
    exit 1
}
