$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$inventory = "C:\Users\Administrator\Desktop\产品进出存2026年6月份.xlsx"
$port = 8787
$args = @("-m", "material_learning.app_server", "--host", "127.0.0.1", "--port", "$port")

if (Test-Path -LiteralPath $inventory) {
  $args += @("--import-inventory", $inventory)
}

Set-Location -LiteralPath $root
Start-Process "http://127.0.0.1:$port/"
python @args
