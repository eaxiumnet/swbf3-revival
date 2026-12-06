# Workaround for the startup patch-order bug (research/rescompiler_and_0112.md): the EXE walks the files in path order
# and only learns templates.war's strings when it reaches assets/bf/embed_wi_v4/data/bf/templates.war, after mgrsetup/
# and setup/ were already checked. A copy at assets/bf/aaa/data/bf/templates.war matches the same path suffix and is
# walked first, so the xr3 cut vehicles and pco1 PC level objects (Hoth's speeders, Endor's fleet) apply.
# The copy itself is never loaded by the game. Remove with -Uninstall.
param(
    [Parameter(Mandatory)] [string]$Game,   # install folder holding BattlefrontIII.exe, Addon\ and DATA\
    [switch]$Uninstall
)
$ErrorActionPreference = 'Stop'
$dir = Join-Path $Game 'Addon\assets\bf\aaa'
if ($Uninstall) { Remove-Item -Recurse -Force $dir -ErrorAction SilentlyContinue; "removed $dir"; return }
$rel = 'assets\bf\embed_wi_v4\data\bf\templates.war'
$src = Join-Path $Game "Addon\$rel"   # an Addon override wins, as in the game
if (-not (Test-Path $src)) { $src = Join-Path $Game "DATA\files\$rel" }
if (-not (Test-Path $src)) { throw "templates.war not found under $Game (Addon or DATA\files)" }
$dst = Join-Path $dir 'data\bf'
New-Item -ItemType Directory -Force $dst | Out-Null
Copy-Item $src $dst -Force
"copied $src -> $dst"
"check: after the next start log.txt should show '[level] (pco1) hoth.war: 2 object(s) ... turned on'"
