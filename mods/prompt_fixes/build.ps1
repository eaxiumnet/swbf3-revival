# Rewrites button prompts the PC port leaves without a key (or without "Hold") in the English string tables.
# Reads the shipped .bs from DATA, applies edits.tsv, then replaces mouse-bound tags (mouse_tags.tsv) with text,
# using tools/mods/bs_strings.py; writes only the changed files into <Game>\Addon.
# Undo: delete <Game>\Addon\assets\bf\strings_wi_v12\english\.
param(
    [Parameter(Mandatory)] [string]$Game,
    [string]$Python = 'python'
)
$ErrorActionPreference = 'Stop'
$tool = Join-Path $PSScriptRoot '..\..\tools\mods\bs_strings.py'
$tags = Join-Path $PSScriptRoot 'mouse_tags.tsv'
$rel = 'assets\bf\strings_wi_v12\english'
$src = Join-Path $Game "DATA\files\$rel"; $dst = Join-Path $Game "Addon\$rel"
New-Item -ItemType Directory -Force $dst | Out-Null
$edits = Import-Csv (Join-Path $PSScriptRoot 'edits.tsv') -Delimiter "`t"
foreach ($f in Get-ChildItem $src -Filter 'strings_*.bs') {
    $cur = $f.FullName; $n = 0
    foreach ($e in $edits | Where-Object file -eq $f.Name) {
        $tmp = Join-Path $env:TEMP ("bs_" + [guid]::NewGuid() + '.bs')
        & $Python -I $tool set $cur $e.key $e.text -o $tmp
        if ($LASTEXITCODE) { throw "set failed: $($f.Name) $($e.key)" }
        $cur = $tmp; $n++
    }
    $tmp = Join-Path $env:TEMP ("bs_" + [guid]::NewGuid() + '.bs')
    $msg = & $Python -I $tool retag $cur $tags -o $tmp
    if ($LASTEXITCODE) { throw "retag failed: $($f.Name)" }
    $re = [int]($msg -replace '.*: (\d+) string.*', '$1')
    if ($n + $re -gt 0) {
        Copy-Item $tmp (Join-Path $dst $f.Name) -Force
        "$($f.Name): $n edit(s), $re string(s) with mouse tags"
    }
}
