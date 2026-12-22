# Prepara la toolchain SSH en Windows: prefiere sshpass si ya está; si no, paramiko aislado.
# No imprime secretos. Se ejecuta una vez; el bootstrap declara el resultado.
# winget instala el alias en WinGet\Links; puede no estar en el PATH de una sesión ya abierta.
$wingetLinks = Join-Path $env:LOCALAPPDATA 'Microsoft\WinGet\Links'
if ($wingetLinks -and (Test-Path -LiteralPath $wingetLinks)) {
    $env:PATH = "$wingetLinks;$env:PATH"
}
if (Get-Command sshpass -ErrorAction SilentlyContinue) {
    Write-Output 'SSH_TOOL=sshpass'
    exit 0
}

$v = if ($env:SSH_VENV) { $env:SSH_VENV } else { 'D:\Temp\opencode\sshcheck-venv' }
$py = Join-Path $v 'Scripts\python.exe'

if (-not (Test-Path -LiteralPath $py)) {
    python -m venv $v
}

& $py -m pip install --quiet paramiko
if ($LASTEXITCODE -ne 0) { throw 'No se pudo instalar paramiko' }

Write-Output "SSH_TOOL=paramiko"
Write-Output "SSH_PY=$py"
