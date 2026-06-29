# Material Learning Assistant Design

## Goal

Build an independent local desktop/web app for a new electronic circuit material salesperson. The app helps the user search internal product codes, learn material properties and sales talking points, and manage supporting documents such as MSDS, SGS, TSCA, PFOS, CTI, and IATF certificates.

The first version should feel complete, not rough: fewer features, but each feature must close the daily workflow of "search one material, understand it, and find usable proof documents."

## Product Direction

- App name: 材料学习助手
- Primary user: new sales staff in the electronic circuit materials industry.
- Primary scene: desktop use during daily work, with mobile support for quick checking.
- Relationship to existing app: independent new software, not a direct modification of `D:\excel push`.
- Reused ideas from existing app: local Python server, static web UI, Excel parsing, material classification, local storage, desktop wrapper, restrained teal business UI.

## Final UI Direction

Desktop uses a dense workbench. Mobile uses segmented tabs.

Desktop layout:

- Left sidebar for navigation, learning progress, and material category progress.
- Top command bar for global search, sync, import, export, and quick filters.
- Main three-column workbench:
  - Product identity and specification breakdown.
  - Inventory, monthly movement, and customer usage.
  - Document status matrix.
- Lower insight strip for learning explanation, sales Q&A, and next actions.
- Bottom product table for related products, search results, and status review.

Mobile layout:

- Compact top bar with menu.
- Search field at the top.
- Segmented tabs: 产品, 学习, 资料, 客户.
- Each tab shows one focused stack instead of compressing the desktop grid.

## Visual System

The app is a product UI, not a marketing site. The interface should feel calm, precise, and practical.

Visual principles:

- Use a restrained light theme for office use.
- Keep the existing teal family from the shipment app as the primary accent.
- Use cards only as functional information panels, not decorative blocks.
- Use clear status colors for document readiness:
  - Teal or green-toned: linked and ready.
  - Amber: needs confirmation.
  - Red: missing or not customer-ready.
  - Neutral: optional or general certificate.
- Use a consistent icon vocabulary:
  - Search: global lookup.
  - Product/list: product catalog.
  - Path/progress: learning path.
  - Document square: evidence library.
  - Diamond/chat: sales Q&A.
  - Warning triangle: next action or missing data.
- Typography should use system UI with Microsoft YaHei and Segoe UI fallbacks.
- Desktop can be dense, but labels, values, and actions must remain scan-friendly.

## Core Features

### 1. Global Search

Search accepts:

- Internal product code, such as `AUJ2001`.
- Product name or model, such as `KTS-PI2025UIH1-2`.
- Specification keywords, such as `PI=2mil`, `AD=25um`, `W250mm`.
- Supplier or family keywords, such as 有沢, 宇部, SKC, 科泰顺, 奥科泰.
- Document keywords, such as MSDS, SGS, TSCA, PFOS, CTI, IATF.

Search result priority:

1. Exact internal code.
2. Exact product/model name.
3. Related specification.
4. Related document.
5. Related category or supplier.

### 2. Product Identity Card

Shows:

- Internal product code.
- Product/model name.
- Product specification.
- Product category.
- Supplier/family when derivable.
- Unit.
- Parsed specification fields: PI thickness, AD glue thickness, width, material family, special marks.
- Related original/new names from the monthly inventory sheet.

### 3. Inventory And Shipment Context

Shows:

- 上月结存.
- 本月进货.
- 本月出货.
- 本月结存.
- Safety stock and warning if present.
- Recent shipment customers when available from existing shipment history imports.
- Similar or same-family products.

### 4. Learning Explanation

For each product or material category, show:

- What the material is used for.
- How to explain key parameters.
- Difference from nearby categories.
- Common customer questions.
- Sales-ready short answer.
- Suggested next related products to learn.

First-version material categories:

- 补强片.
- 覆盖膜.
- 纯胶膜.
- 基材 / FCCL.
- 屏蔽膜.
- 有沢材料.

### 5. Document Evidence Library

The app indexes the document archive and local folders, then connects documents to products, families, suppliers, and report types.

Document status fields:

- Report type: MSDS, SGS, PFOS, TSCA, CTI, IATF, other.
- File path.
- Matched product/family/supplier.
- Report date when parseable from filename or metadata.
- Customer-ready flag.
- Status: ready, needs confirmation, missing, optional.

First version does not need full AI document Q&A. It must support search, association, opening original files, and marking whether a file is customer-ready.

## Data Sources

Primary local sources:

- `C:\Users\Administrator\Desktop\产品进出存2026年6月份.xlsx`
- `C:\Users\Administrator\Desktop\内部产品编码表-更新26.1.27.xlsx`
- `D:\AriFile\AriFile.rar`
- Existing reference project: `D:\excel push`

The app should be able to import future monthly inventory workbooks, not hard-code June 2026.

## Data Model

Core tables:

- `products`
  - `internal_code`
  - `product_name`
  - `product_spec`
  - `category`
  - `supplier`
  - `unit`
  - `source_workbook`
  - `source_sheet`
  - `updated_at`

- `product_movements`
  - `internal_code`
  - `period`
  - `opening_qty`
  - `in_qty`
  - `out_qty`
  - `closing_qty`
  - `safety_stock`
  - `warning`

- `spec_facts`
  - `internal_code`
  - `pi_thickness`
  - `ad_thickness`
  - `width`
  - `raw_spec`
  - `parse_confidence`

- `learning_cards`
  - `category`
  - `summary`
  - `key_parameters`
  - `sales_talk`
  - `common_questions`
  - `related_categories`

- `documents`
  - `document_id`
  - `file_path`
  - `file_name`
  - `document_type`
  - `supplier`
  - `matched_code`
  - `matched_family`
  - `report_date`
  - `customer_ready`
  - `status`

- `learning_progress`
  - `user_scope`
  - `category`
  - `internal_code`
  - `status`
  - `last_reviewed_at`

## Architecture

Use the same proven style as `D:\excel push`:

- Python local backend using a small HTTP server.
- Static HTML/CSS/JavaScript frontend.
- Local SQLite database for indexed product data, document metadata, learning progress, and settings.
- Desktop wrapper later, following the existing `desktop_app.py` pattern.
- No npm frontend framework required for version 1 unless implementation later proves it necessary.

Suggested modules:

- `inventory_importer.py`: reads monthly inventory and product code workbooks.
- `spec_parser.py`: parses PI, AD, width, supplier/family signals.
- `document_indexer.py`: scans extracted document folders and indexes report metadata.
- `learning_content.py`: stores category explanations and sales Q&A.
- `app_server.py`: local API and static file server.
- `web/`: product UI.

## Data Flow

1. User imports product/inventory workbook.
2. Backend extracts product rows and monthly movement rows.
3. Spec parser derives normalized parameters.
4. User imports or points to document archive/folder.
5. Document indexer builds document metadata and tentative links.
6. User searches a code, model, spec, supplier, or report type.
7. Backend returns product card, movement context, learning card, document status, and related records.
8. Frontend renders dense desktop workbench or mobile segmented view.

## Error Handling

The app must show specific, actionable errors:

- Workbook missing expected sheets.
- Required columns missing.
- Product code duplicated.
- Product spec could not be parsed.
- Archive cannot be read.
- Document filename cannot be classified.
- Linked document file no longer exists.

Error surfaces:

- Import summary panel.
- Per-product warning badge.
- Document status matrix.
- Review table for unresolved items.

## Acceptance Criteria

First version is successful when:

- Searching an exact internal code returns a complete product identity card in under 3 seconds on local data.
- The app correctly reads the monthly inventory report and internal product code workbook.
- At least the six first-version material categories have learning cards.
- The UI shows inventory movement, category explanation, document status, and next actions on the same desktop screen.
- Mobile view uses segmented tabs and does not require horizontal scrolling for the main cards.
- Document library can index files, search them, open original files, and mark customer-ready status.
- Missing or uncertain data is visible as a status, not silently hidden.

## Testing Plan

- Unit tests for workbook parsing.
- Unit tests for specification parsing, including `PI=2mil`, `AD=25um`, `W250mm`, mixed Chinese punctuation, and missing fields.
- Unit tests for document type classification from filenames.
- Integration test for search result assembly from imported data.
- Frontend smoke test for desktop and mobile layout.
- Manual test using the June 2026 workbook and a small extracted sample from `AriFile.rar`.

## Out Of Scope For Version 1

- Full AI chat over every PDF.
- Cloud sync.
- Multi-user permissions.
- Automatic customer email sending.
- Replacing the existing shipment dashboard.
- Editing source Excel files in place.

## Implementation Decisions

- Document import accepts either an extracted folder or an archive file. If archive extraction is not available on the machine, the app shows a clear action message and allows the user to choose an extracted folder instead.
- Learning cards start as versioned local Markdown or JSON seed files, not as database-only content. In-app editing is out of scope for version 1.
- Version 1 is built web-first, then packaged with the same desktop wrapper pattern used by `D:\excel push` after the core import/search flow passes verification.
