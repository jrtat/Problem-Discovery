# Grant the current user full control on every SMMBench workspace.
# DSH's sandbox provisions its workspace grant with SetNamedSecurityInfoW,
# which needs WRITE_DAC/WRITE_OWNER on the workspace directory itself; the
# inherited entries alone are not enough, so each workspace needs its own
# explicit allow ACE. Idempotent: running it twice changes nothing.
#
# Usage: powershell -NoProfile -File fix_acl.ps1 [-Work <dir>]
param(
    [string]$Work = "D:\DSH\final_task_find_problem\case10\work"
)
$ErrorActionPreference = "Stop"
$user = "$env:USERDOMAIN\$env:USERNAME"
$dirs = Get-ChildItem -LiteralPath $Work -Directory -ErrorAction Stop
Write-Output "workspaces: $($dirs.Count)  user: $user"

$granted = 0
$failed = 0
foreach ($d in $dirs) {
    $out = & icacls $d.FullName /grant "${user}:(OI)(CI)(F)" 2>&1
    if ($LASTEXITCODE -eq 0) {
        $granted++
    } else {
        $failed++
        Write-Output "FAIL $($d.FullName): $out"
    }
}

# the parent directories the sandbox also touches
foreach ($p in @($Work, (Split-Path $Work -Parent))) {
    $null = & icacls $p /grant "${user}:(OI)(CI)(F)" 2>&1
}

Write-Output "granted=$granted failed=$failed"
$sample = $dirs[0].FullName
$acl = (& icacls $sample) -join "`n"
if ($acl -match [regex]::Escape("${user}:(OI)(CI)(F)")) {
    Write-Output "VERIFY ok: explicit FullControl present on $sample"
} else {
    Write-Output "VERIFY failed: no explicit FullControl on $sample"
    exit 1
}
exit 0