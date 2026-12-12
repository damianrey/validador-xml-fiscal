# Gera dist\ValidadorXMLFiscal (onedir) e o ZIP portátil.
$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)
$py = ".venv\Scripts\python.exe"
& $py -m PyInstaller --noconfirm packaging\validador.spec
if ($LASTEXITCODE -ne 0) { throw "PyInstaller falhou" }
$versao = & $py -c "from validador.versao import VERSAO_APP; print(VERSAO_APP)"
$pasta = "dist\ValidadorXMLFiscal"
foreach ($sub in "pacotes", "base", "logs") { New-Item -ItemType Directory -Force "$pasta\$sub" | Out-Null }
$zip = "dist\ValidadorXMLFiscal-$versao.zip"
Compress-Archive -Path $pasta -DestinationPath $zip -Force
$mb = [math]::Round((Get-Item $zip).Length / 1MB, 1)
$hash = (Get-FileHash $zip -Algorithm SHA256).Hash
Write-Host "ZIP: $zip ($mb MB)"
Write-Host "SHA-256: $hash"
