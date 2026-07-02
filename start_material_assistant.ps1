$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$desktop = [Environment]::GetFolderPath("Desktop")
$port = 8787

Set-Location -LiteralPath $root

$inventory = python -c "from pathlib import Path; from material_learning.xlsx_reader import sheet_paths; desktop=Path(r'$desktop'); target='\u8fdb\u51fa\u5b58\u6708\u62a5\u8868'; matches=[]; [matches.append(str(p)) for p in desktop.glob('*.xlsx') if not p.name.startswith('~$') and target in sheet_paths(p)]; print(matches[0] if matches else '')"
$productCodes = python -c "from pathlib import Path; from material_learning.xlsx_reader import read_sheet_rows, sheet_paths; desktop=Path(r'$desktop'); target='\u5185\u90e8\u7f16\u7801'; matches=[]; [matches.append(str(p)) for p in desktop.glob('*.xlsx') if not p.name.startswith('~$') and any(target in ''.join(map(str, row)) for sheet in sheet_paths(p) for row in read_sheet_rows(p, sheet)[:40])]; print(matches[0] if matches else '')"
$documents = "D:\AriFile\AriFile.rar"
$knowledgeDocumentFolders = @(
  'D:\AriFile\有沢资料',
  'D:\AriFile\奥科泰，科泰顺'
)

$args = @("-m", "material_learning.app_server", "--host", "127.0.0.1", "--port", "$port")

if ($inventory -and (Test-Path -LiteralPath $inventory)) {
  $args += @("--import-inventory", $inventory)
}

if ($productCodes -and (Test-Path -LiteralPath $productCodes)) {
  $args += @("--import-product-codes", $productCodes)
}

if (Test-Path -LiteralPath $documents) {
  $args += @("--import-documents", $documents)
}

foreach ($folder in $knowledgeDocumentFolders) {
  if (Test-Path -LiteralPath $folder) {
    $args += @("--import-knowledge-documents", $folder)
  }
}

Start-Process "http://127.0.0.1:$port/"
python @args
