# Carga agent-shared.env en el proceso que ejecuta el comando. Nunca imprime valores.
[CmdletBinding(PositionalBinding = $false)]
param(
    [string]$EnvPath = (Join-Path (Get-Location).Path '../agent-shared.env'),
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$Command
)

if (-not (Test-Path -LiteralPath $EnvPath)) {
    Write-Error "No existe $EnvPath"
    exit 2
}

foreach ($line in Get-Content -LiteralPath $EnvPath) {
    $t = $line.Trim()
    if (-not $t -or $t.StartsWith('#')) { continue }
    if ($t -notmatch '^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)$') { continue }
    $name = $Matches[1]
    $value = $Matches[2].Trim()
    if ($value.Length -ge 2 -and $value[0] -eq '"' -and $value[$value.Length - 1] -eq '"') {
        $value = $value.Substring(1, $value.Length - 2)
    }
    Set-Item -Path "Env:$name" -Value $value
}

# sshpass lee la contraseña de SSHPASS: nunca pasarla como argumento visible.
if ($env:SSH_PASS) { $env:SSHPASS = $env:SSH_PASS }

if (-not $Command -or $Command.Count -eq 0) {
    Write-Error 'Falta el comando a ejecutar'
    exit 2
}

$resto = @($Command | Select-Object -Skip 1)
& $Command[0] @resto
exit $LASTEXITCODE
