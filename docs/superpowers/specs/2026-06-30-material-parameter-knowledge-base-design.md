# Material Parameter Knowledge Base Design

## Goal

Build the first durable knowledge layer for the material learning assistant. The feature turns company files for PI stiffener materials and Arisawa pure adhesive / coverlay / FCCL materials into structured parameter cards, comparison tables, and customer-problem evidence. It should help a new salesperson learn exact material properties instead of relying only on broad family rules.

## User Problem

The current app can import internal product codes, inventory movement, and file names. It can also give a first-pass material-family recommendation from customer language. That is not enough for real sales learning because customer questions often depend on hard data:

- overflow amount / resin flow
- peel strength
- Tg
- CTE
- elastic modulus
- hardness
- tensile strength
- elongation
- storage condition
- press condition
- low-Dk / low-loss properties

The app must show which parameters are known, which are missing, and which source file supports each value.

## Initial Scope

Focus on two material groups first.

### PI Stiffener Materials

Sources include UBE, SKC, OKT, and KTS PI stiffener documents under `D:\AriFile\奥科泰，科泰顺` plus related PI workbooks on the Desktop.

The first structured parameters are:

- PI thickness
- adhesive thickness
- total thickness when available
- hardness
- elastic modulus
- tensile strength
- elongation
- density
- storage condition
- shelf life
- recommended application position

Customer problems covered:

- stiffener peeling
- connector support
- insertion-area lifting
- gold finger or pad support
- hardness or stiffness mismatch

### Arisawa Adhesive, Coverlay, and FCCL

Sources include Arisawa files under `D:\AriFile\有沢资料`.

The first structured parameters are:

- overflow amount / resin flow
- peel strength
- Tg
- CTE
- dielectric / low-Dk notes
- ion migration resistance
- press condition
- adhesive type
- product structure
- copper / PI construction for FCCL when available

Customer problems covered:

- bubbles
- delamination
- glue overflow
- dynamic bending
- high-temperature reliability
- high-frequency / low-loss material selection

## Non-Goals For V1

- Do not promise perfect OCR for every scanned PDF.
- Do not auto-approve final material selection for customers.
- Do not invent missing values.
- Do not deeply parse every certificate type in the archive.
- Do not replace engineering review for high-risk customer design decisions.

## Evidence Rules

Every extracted parameter must keep:

- `value`
- `unit`
- `source_file`
- `source_path`
- `source_page_or_sheet` when available
- `confidence`: `high`, `medium`, `low`, or `manual`
- `review_status`: `unreviewed`, `reviewed`, or `needs_correction`

If a parameter is missing, the UI shows `待补充` instead of hiding the field. If a value is uncertain, the UI shows a visible `需确认` state.

## Data Model

Add a material knowledge layer separate from the existing product table.

### `source_documents`

Stores indexed source files.

- `document_id`
- `file_path`
- `file_name`
- `supplier`
- `material_family`
- `document_type`
- `status`
- `indexed_at`

### `material_profiles`

Stores one material or product-series card.

- `profile_id`
- `supplier`
- `material_family`
- `material_name`
- `series`
- `application_summary`
- `source_document_ids`
- `review_status`

### `material_parameters`

Stores structured values.

- `parameter_id`
- `profile_id`
- `parameter_key`
- `label_zh`
- `value`
- `unit`
- `condition`
- `source_document_id`
- `source_locator`
- `confidence`
- `review_status`

### `customer_problem_links`

Connects parameters to sales questions and customer symptoms.

- `problem_key`
- `problem_label`
- `material_family`
- `parameter_keys`
- `questions_to_ask`
- `risk_notes`

## Extraction Strategy

V1 uses a practical staged extractor:

1. Index file names and folders from `D:\AriFile\有沢资料` and `D:\AriFile\奥科泰，科泰顺`.
2. Classify files by supplier, material family, and document type using path and file-name patterns.
3. Parse Excel workbooks first, because tables are more reliable than scanned PDFs.
4. Extract text from readable PDFs when available.
5. Create low-confidence seed cards from file names when values are not yet extractable.
6. Allow manual correction later by keeping `review_status` on every value.

## UI Design

Desktop remains a dense workbench. Add a `参数库` section within the existing product-library workflow rather than a marketing-style page.

### Material Parameter Card

Shows one material or material series:

- material name / supplier / family
- key parameters grouped by mechanical, thermal, electrical, processing, and storage
- source badges for TDS, specification, test report, SGS, MSDS
- missing fields marked `待补充`
- uncertain fields marked `需确认`

### Comparison Table

Supports side-by-side comparison within one family:

- PI stiffener comparison by thickness, adhesive, modulus, hardness, tensile strength, elongation
- Arisawa adhesive / coverlay / FCCL comparison by Tg, CTE, peel strength, overflow, press condition, low-Dk notes

The table keeps compact desktop density and uses horizontal scrolling only inside the table container on small screens.

### Customer Evidence Panel

Enhance the existing customer advisor result. For each recommendation, show:

- matching material profiles
- relevant parameters
- source file names
- missing information that should be requested from the customer or checked in TDS

Example: for `溢胶`, show overflow / resin-flow related parameters and source files. For `补强脱落`, show stiffener family plus peel / adhesive / press-condition evidence when available.

## API Design

Add read-only endpoints first.

- `GET /api/material-profiles?q=&family=&supplier=&limit=`
- `GET /api/material-profile?id=`
- `GET /api/material-parameters?family=&parameter=`
- `GET /api/material-compare?family=&ids=`
- Extend `GET /api/advice` to include `evidence_profiles` and `missing_parameters`.

Add import command options:

- `--import-knowledge-documents D:\AriFile\有沢资料`
- `--import-knowledge-documents D:\AriFile\奥科泰，科泰顺`

## Testing

Unit tests:

- file classifier maps known Arisawa and OKT/KTS paths to the right supplier and material family
- Excel extraction creates parameter rows with units and source sheet
- missing parameters stay visible as `待补充`
- uncertain PDF-derived values keep low confidence
- customer advisor returns evidence profiles when matching knowledge exists

Browser smoke tests:

- desktop can search a PI stiffener profile and view parameters
- desktop can compare two PI profiles
- customer advisor for `溢胶` shows related Arisawa evidence when indexed
- mobile parameter card does not overflow horizontally outside table containers

## Success Criteria

- The app indexes real files from both selected folders, not only `AriFile.rar`.
- A salesperson can open one material card and see known values, missing values, and source files.
- At least PI stiffener and Arisawa adhesive / coverlay / FCCL families have useful first-pass parameter cards.
- Customer advisor results become evidence-backed instead of only rule-backed.
- No parameter is shown without a source or visible uncertainty state.
