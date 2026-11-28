$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new()

$path = Join-Path (Split-Path $PSScriptRoot -Parent) 'out\cards.tsv'
$lines = Get-Content -LiteralPath $path -Encoding UTF8

$rows = New-Object System.Collections.Generic.List[object]
foreach ($l in $lines) {
    if ([string]::IsNullOrWhiteSpace($l)) { continue }
    $p = $l -split '\|', 8
    $rows.Add([pscustomobject]@{
        id      = $p[0]
        title   = $p[1]
        company = $p[2]
        city    = $p[3]
        grade   = $p[4]
        salary  = $p[5]
        remote  = $p[6]
        skills  = $p[7]
    })
}

$total = $rows.Count
Write-Output "=== TOTAL CARDS: $total"
Write-Output ("unique ids: " + ($rows.id | Sort-Object -Unique).Count)

# ---- skills ----
$sk = @{}
$noTag = 0
foreach ($r in $rows) {
    $parts = @($r.skills -split ';' | Where-Object { $_.Trim() -ne '' })
    if ($parts.Count -eq 0) { $noTag++ }
    foreach ($s in $parts) {
        $k = $s.Trim()
        if ($sk.ContainsKey($k)) { $sk[$k]++ } else { $sk[$k] = 1 }
    }
}
Write-Output "=== CARDS WITHOUT TAGS: $noTag"
Write-Output "=== UNIQUE SKILLS: $($sk.Count)"
Write-Output "=== TOP 25 SKILLS"
$sk.GetEnumerator() | Sort-Object -Property @{Expression='Value';Descending=$true}, @{Expression='Name';Descending=$false} |
    Select-Object -First 25 |
    ForEach-Object { "{0}`t{1}`t{2:N1}%" -f $_.Name, $_.Value, (100.0 * $_.Value / $total) }

# ---- grades ----
Write-Output "=== GRADES"
$rows | Group-Object grade | Sort-Object Count -Descending | ForEach-Object {
    $g = if ($_.Name -eq '') { '(не указан)' } else { $_.Name }
    "{0}`t{1}`t{2:N1}%" -f $g, $_.Count, (100.0 * $_.Count / $total)
}

# ---- remote ----
$rem = ($rows | Where-Object { $_.remote -eq 'yes' }).Count
"{0}`t{1}`t{2:N1}%" -f 'REMOTE (Можно удалённо)', $rem, (100.0 * $rem / $total)

# ---- cities ----
Write-Output "=== CITIES (primary, top 10)"
$rows | Where-Object { $_.city -ne '' } | Group-Object city | Sort-Object Count -Descending | Select-Object -First 10 | ForEach-Object {
    "{0}`t{1}" -f $_.Name, $_.Count
}
Write-Output ("no city field: " + ($rows | Where-Object { $_.city -eq '' }).Count)

# ---- salary ----
$sal = New-Object System.Collections.Generic.List[object]
foreach ($r in $rows) {
    $s = $r.salary.Trim()
    if ($s -eq '') { continue }
    if ($s -match '^(\d+)-(\d+)$') { $lo = [int]$matches[1]; $hi = [int]$matches[2] }
    elseif ($s -match '^(\d+)-$')      { $lo = [int]$matches[1]; $hi = $null }
    elseif ($s -match '^-(\d+)$')      { $lo = $null; $hi = [int]$matches[1] }
    else { throw "bad salary: $s" }
    $mid = if ($lo -ne $null -and $hi -ne $null) { ($lo + $hi) / 2 } elseif ($lo -ne $null) { $lo } else { $hi }
    $sal.Add([pscustomobject]@{ id = $r.id; lo = $lo; hi = $hi; mid = $mid; title = $r.title })
}
Write-Output "=== SALARY"
Write-Output ("cards with salary: " + $sal.Count + " (" + [math]::Round(100.0 * $sal.Count / $total, 1) + "%)")
Write-Output ("min: " + ($sal | Measure-Object lo -Minimum).Minimum)
Write-Output ("max: " + ($sal | Measure-Object hi -Maximum).Maximum)
$mids = $sal | ForEach-Object { $_.mid } | Sort-Object
$n = $mids.Count
if ($n % 2 -eq 0) { $median = ($mids[$n/2 - 1] + $mids[$n/2]) / 2 } else { $median = $mids[[math]::Floor($n/2)] }
Write-Output ("median (midpoint): " + $median)
$los = $sal | Where-Object { $_.lo -ne $null } | ForEach-Object { $_.lo } | Sort-Object
$his = $sal | Where-Object { $_.hi -ne $null } | ForEach-Object { $_.hi } | Sort-Object
Write-Output ("lo min: " + $los[0] + " / lo max: " + $los[-1] + " / hi min: " + $his[0] + " / hi max: " + $his[-1])
$sal | ForEach-Object { "{0}`t{1}`t{2}`t{3}" -f $_.id, $_.lo, $_.hi, $_.title }

# ---- "аналитик данных" wording ----
Write-Output "=== TITLE WORDING"
Write-Output ("title contains 'данн': " + ($rows | Where-Object { $_.title -match 'данн' }).Count)
Write-Output ("title contains 'Data Analyst'/'data': " + ($rows | Where-Object { $_.title -match '(?i)data' }).Count)
Write-Output ("company counts (top 8):")
$rows | Group-Object company | Sort-Object Count -Descending | Select-Object -First 8 | ForEach-Object { "{0}`t{1}" -f $_.Name, $_.Count }
