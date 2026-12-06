# Rewrites button prompts the PC port leaves without a key (or without "Hold") in the English string tables.
# Reads the shipped .bs from DATA, applies edits.tsv with tools/mods/bs_strings.py, writes into <Game>\Addon.
# Undo: delete <Game>\Addon\assets\bf\strings_wi_v12\english\.
param(
    [Parameter(Mandatory)] [string]$Game,
    [string]$Python = 'python'
)
$ErrorActionPreference = 'Stop'
$tool = Join-Path $PSScriptRoot '..\..\tools\mods\bs_strings.py'
$rel = 'assets\bf\strings_wi_v12\english'
$src = Join-Path $Game "DATA\files\$rel"; $dst = Join-Path $Game "Addon\$rel"
New-Item -ItemType Directory -Force $dst | Out-Null
$edits = Import-Csv (Join-Path $PSScriptRoot 'edits.tsv') -Delimiter "`t"
foreach ($g in $edits | Group-Object file) {
    $cur = Join-Path $src $g.Name
    foreach ($e in $g.Group) {
        $tmp = Join-Path $env:TEMP ("bs_" + [guid]::NewGuid() + '.bs')
        & $Python -I $tool set $cur $e.key $e.text -o $tmp
        if ($LASTEXITCODE) { throw "set failed: $($g.Name) $($e.key)" }
        $cur = $tmp
    }
    Copy-Item $cur (Join-Path $dst $g.Name) -Force
    "$($g.Name): $($g.Count) edit(s)"
}
