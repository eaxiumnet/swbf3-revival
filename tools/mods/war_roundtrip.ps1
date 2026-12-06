# Round-trip gate for rcases' FrdEmbeddedResCompiler: compile .res sources against the game's templates.war and
# compare each result with the shipped .war, byte-wise and (if different) semantically via the decompiler.
# Run in a scratch folder only (a copy of DATA\files\data overlaid with the compiler bundle's data); never in DATA\.
param(
    [Parameter(Mandatory)] [string]$Work,      # scratch folder holding the compiler exes + data\ tree
    [Parameter(Mandatory)] [string]$Embed,     # shipped ...\DATA\files\assets\bf\embed_wi_v4
    [string[]]$Res = @('data/bf/mgrsetup/guninfomgr.res', 'data/bf/mgrsetup/hudmgr.res', 'data/bf/setup/hoth/hoth.res')
)
$ErrorActionPreference = 'Stop'
$templates = Join-Path $Embed 'data\bf\templates.war'
Push-Location $Work
try {
    $out = Join-Path $Work 'rt_out'; Remove-Item -Recurse -Force $out -ErrorAction SilentlyContinue
    & .\FrdEmbeddedResCompiler.exe -I '.' -o $out -l $templates @Res | Out-Null
    if ($LASTEXITCODE) { throw "compiler exit $LASTEXITCODE" }
    foreach ($r in $Res) {
        $rel = [IO.Path]::ChangeExtension($r, '.war') -replace '/', '\'
        $new = Join-Path $out $rel; $old = Join-Path $Embed $rel
        if ((Get-FileHash $new).Hash -eq (Get-FileHash $old).Hash) { "IDENTICAL  $rel"; continue }
        $leaf = Split-Path $rel -Leaf; $cmp = Join-Path $Work "rt_cmp\$leaf"
        foreach ($side in @{n = 'old'; f = $old }, @{n = 'new'; f = $new }) {
            $d = Join-Path $cmp $side.n; New-Item -ItemType Directory -Force $d | Out-Null; Copy-Item $side.f $d
            & .\FrdEmbeddedResDecompiler.exe -t $templates -i $d -o $d -p $leaf | Out-Null
        }
        $res = [IO.Path]::ChangeExtension($leaf, '.res')
        $diff = git diff --no-index -U0 (Join-Path $cmp "old\$res") (Join-Path $cmp "new\$res") |
            Where-Object { $_ -match '^[+-][^+-]' -and $_ -notmatch 'Decompiled|\*\* ' }
        $preload = Select-String -Quiet -Path (Join-Path $cmp "old\$res") -Pattern 'Preload Entries'
        "{0,-10} {1}  ({2} differing lines{3})" -f ($(if ($diff) { 'DIFFERENT' } else { 'SAME-DATA' })), $rel, @($diff).Count,
            $(if ($preload) { '; shipped file has Preload Entries the compiler does not emit' } else { '' })
    }
} finally { Pop-Location }
