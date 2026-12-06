# Rebuilds the fixpack_ai Addon overlay from your own copies of the game files.
# Each constants file = the Wii file with every key the FreeRadicalArchive 360 fix pack changed (vs unpatched 70217) applied.
param(
    [string]$Wii   = "$env:USERPROFILE\Downloads\SWBF3_extracted\wii_r2.91120a\Battlefront III r2.91120a Unpacked\DATA\files",
    [string]$Base  = "$env:USERPROFILE\Downloads\SWBF3_extracted\x360_70217\Star Wars BattleFront III 70217",
    [string]$Fix   = "$env:USERPROFILE\Downloads\SWBF3_extracted\fixes_data",
    [string]$Out   = "$PSScriptRoot\out\Addon",
    [string]$Python = 'python'
)
$ErrorActionPreference = 'Stop'
$merge = Join-Path $PSScriptRoot '..\..\tools\mods\keymerge.py'
foreach ($rel in Get-Content (Join-Path $PSScriptRoot 'installed_files.txt')) {
    $rel = $rel.Trim() -replace '^Addon[\\/]', ''
    if (-not $rel) { continue }
    $paths = $Wii, $Base, $Fix | ForEach-Object { Join-Path $_ $rel }
    foreach ($p in $paths) { if (-not (Test-Path $p)) { throw "missing input: $p" } }
    $dst = Join-Path $Out $rel
    New-Item -ItemType Directory -Force (Split-Path $dst) | Out-Null
    Write-Host -NoNewline "$rel : "
    & $Python -I $merge @paths $dst
    if ($LASTEXITCODE) { throw "keymerge failed on $rel" }
}
Write-Host "Built into $Out. Install: copy its contents over <game>\Addon\. Uninstall: delete the files listed in installed_files.txt."
