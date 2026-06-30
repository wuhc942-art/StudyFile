# Learning Loop 2.0 + Product Library 2.0 Design

## Objective

Upgrade the material learning assistant from a search-first lookup tool into a daily sales learning workbench. The next version should help a new salesperson scan the product library, choose what to learn next, see progress, and connect each material explanation back to inventory and document evidence.

## Users And Jobs

- New sales staff need to learn material categories, internal product codes, key parameters, and customer talking points.
- During customer work, they need to search a product code and quickly see what the material is, current stock movement, related documents, and the next useful learning action.
- During study time, they need a clear sense of progress: what is learned, what still needs review, and which products have missing evidence.

## Recommended Approach

Build a hybrid of learning-loop and product-library improvements.

The desktop experience remains a dense workbench. It adds a compact learning path rail and a richer product table that can be scanned without opening separate pages. The mobile experience keeps segmented tabs, but each tab gets a clearer single job: product detail, learning, documents, or customer action.

This is preferable to a pure visual polish pass because it improves the daily workflow, not only the surface. It is also safer than building a large document-management system first, because learning progress and product scanning can be implemented with the current SQLite store and existing import pipeline.

## Desktop UX

The desktop layout keeps the current sidebar, command bar, status panel, and card grid. The next version adds:

- A learning progress module in the sidebar with learned, reviewing, and missing-evidence counts.
- A "today" learning queue derived from current search results and categories with incomplete document status.
- A product library table below the detail cards with dense columns: internal code, product name, category, supplier, PI, AD, width, closing quantity, document state, and learning state.
- Row selection in the product table that loads the product detail cards without requiring a new search.
- Clear status badges for "已掌握", "复习中", "待学习", "缺资料", and "客户可发".

The surface should stay restrained and practical: no marketing hero, no decorative gradients, and no oversized cards. Data density is acceptable as long as labels, spacing, and active states remain clear.

## Mobile UX

Mobile continues to use four segmented tabs: 产品, 学习, 资料, 客户.

- 产品: selected product identity, key parameters, and inventory.
- 学习: category explanation, key parameters, and a prominent learning-state control.
- 资料: matched documents, missing evidence, and customer-ready actions.
- 客户: sales talk, common questions, and next action.

Mobile should avoid table-like density. The product library can become a compact list with code, category, supplier, and one status badge per row.

## Data Model

Add lightweight learning state without changing imported workbook data:

- `learning_status` table keyed by `internal_code`.
- Fields: `internal_code`, `status`, `review_count`, `last_reviewed_at`, `updated_at`.
- Valid statuses: `new`, `learning`, `reviewing`, `mastered`.

Document readiness remains in the existing `documents.customer_ready` field. Product document state is computed from matched documents:

- `missing`: no matched documents.
- `needs_extraction`: only archive or not-ready documents are available.
- `ready`: at least one matched ready or customer-ready document.
- `customer_ready`: at least one matched document is marked customer-ready.

## API Changes

Add endpoints:

- `GET /api/products?q=&category=&status=&limit=` returns dense product rows with latest movement, document state, and learning state.
- `GET /api/learning-summary` returns counts by learning state, counts by category, and a small daily queue.
- `GET /api/product?code=` returns the same payload used by search for one exact product.
- `GET /api/set-learning-status?code=&status=` updates learning state.

Keep existing `/api/search`, `/api/documents`, `/api/mark-document-ready`, and `/api/open-document` stable.

## Error Handling

- Invalid learning status returns a JSON error and does not modify data.
- Missing product code returns a clear empty state, not a crash.
- Product list API caps results to a conservative limit to keep the local UI responsive.
- Old databases should migrate automatically with `CREATE TABLE IF NOT EXISTS`.

## Testing

Add unit tests for:

- Saving and reading learning status.
- Product list rows include latest movement, computed document state, and learning state.
- Learning summary counts products by status and category.
- Invalid status is rejected.
- Product table row payload stays stable when a product has no documents or no movement.

Add browser smoke checks for:

- Desktop product table renders and selecting a row loads detail.
- Mobile tabs still show product, learning, documents, and customer content.
- Learning state can be changed and persists after reload.

## Non-Goals

- No cloud sync, login, or multi-user accounts.
- No full RAR extraction workflow in this pass.
- No AI-generated material descriptions beyond the curated learning cards already stored locally.
- No broad redesign of the visual identity.

## Success Criteria

- A new salesperson can open the app and immediately see both "what should I learn next" and "which products are in the library".
- Searching `AUJ2001` still works exactly as before.
- The product library can be scanned on desktop without feeling like a marketing page.
- Learning status changes persist locally.
- All existing tests continue to pass, and new tests cover the learning-loop behavior.
