# 材料学习助手

本项目是一个本地运行的电子电路材料学习与查询工具。第一版面向新人销售，支持内部编码查询、材料参数解释、库存进出信息、资料证据状态和学习路径。

## Development

```powershell
python -m unittest discover -s tests -v
python -m material_learning.app_server --host 127.0.0.1 --port 8787
```

Open `http://127.0.0.1:8787/`.

## Import Inventory

```powershell
python -m material_learning.app_server --import-inventory "C:\Users\Administrator\Desktop\产品进出存2026年6月份.xlsx" --import-product-codes "C:\Users\Administrator\Desktop\内部产品编码表-更新26.1.27.xlsx" --host 127.0.0.1 --port 8787
```

After the server starts, search `AUJ2001` or another internal product code from the workbook. Inventory imports keep monthly movement history; product-code imports enrich names, specs, categories, and units.

## Import Documents

The app can import an extracted document folder:

```powershell
python -m material_learning.app_server --import-documents "D:\AriFile\extracted" --host 127.0.0.1 --port 8787
```

If you pass `D:\AriFile\AriFile.rar` directly, the app records the archive as a file that needs extraction. Extracting the archive first gives better document matching.

## Import Material Knowledge

```powershell
python -m material_learning.app_server `
  --import-knowledge-documents "D:\AriFile\有沢资料" `
  --import-knowledge-documents "D:\AriFile\奥科泰，科泰顺" `
  --host 127.0.0.1 --port 8787
```

V1 creates sourced material cards from the imported knowledge documents. Missing parameters are shown as `待补充`.

## Learning Loop

The app keeps local learning status per internal product code. Use the product detail learning controls to mark a product as 待学习, 学习中, 复习中, or 已掌握. The product library table combines imported product data, latest movement, document state, and learning state so new sales staff can scan what to study next.

## Customer Need Advisor

Use the 客户需求诊断 panel to type customer applications or problem symptoms such as 补强脱落, 动态弯折, 保护线路, 层间粘结, 起泡, 分层, or 溢胶. The advisor returns a material family direction, follow-up questions, risk checks, and product-library search terms.

## One-Click Local Start

```powershell
.\start_material_assistant.ps1
```

The script scans the Desktop for the June 2026 inventory workbook and the internal product-code workbook when present, starts the local server, and opens the app in your browser.
