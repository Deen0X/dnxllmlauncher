# Muestra solo nombres y estado de las variables. NUNCA imprime valores.
param(
    [string]$EnvPath = (Join-Path (Get-Location).Path '../agent-shared.env')
)

if (-not (Test-Path -LiteralPath $EnvPath)) {
    Write-Output "NO EXISTE: $EnvPath"
    exit 2
}

$filas = @()
foreach ($line in Get-Content -LiteralPath $EnvPath) {
    $t = $line.Trim()
    if (-not $t -or $t.StartsWith('#')) { continue }
    if ($t -notmatch '^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)$') { continue }
    $name = $Matches[1]
    $value = $Matches[2].Trim()
    if ($value.Length -ge 2 -and $value[0] -eq '"' -and $value[$value.Length - 1] -eq '"') {
        $value = $value.Substring(1, $value.Length - 2)
    }
    $estado = 'VACIO'
    if ($value.Length -gt 0) { $estado = 'CONFIGURADO' }
    $filas += [pscustomobject]@{ Nombre = $name; Estado = $estado }
}

if ($filas.Count -eq 0) {
    Write-Output 'Sin variables.'
    exit 0
}

$filas | Format-Table -AutoSize | Out-String -Width 200 | Write-Output
