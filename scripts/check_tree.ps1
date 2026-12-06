# Pre-commit guard: fail if anything staged is large, has a game/binary extension, or looks like a secret.
# Install once: git config core.hooksPath .githooks
$ErrorActionPreference = 'Stop'
$bad = @()
$banned = '\.(war|wit|res|raw|dol|elf|xex|pdb|map|exe|dll|bin|x2t|rar|zip|7z|iso|wbfs|lvl|c)$'
foreach ($f in git diff --cached --name-only --diff-filter=ACMR) {
    if ($f -match $banned) { $bad += "banned extension: $f"; continue }
    $size = (git cat-file -s ":$f")
    $limit = if ($f -like 'dumps/*') { 2MB } else { 1MB }  # documented tables in dumps/ may be larger
    if ([int64]$size -gt $limit) { $bad += "over 1 MB ($size): $f" }
    $text = git show ":$f" | Out-String
    if ($text -match '(gh[opsu]_[A-Za-z0-9]{30,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY|xox[bap]-[0-9A-Za-z-]{10,})') { $bad += "possible secret: $f" }
}
if ($bad) { $bad | ForEach-Object { Write-Host $_ }; exit 1 }
