# Customer Need Material Advisor Design

## Objective

Build a local FPC material advisor that helps a new sales person understand customer needs and decide which material family to recommend. The feature should turn customer language such as "dynamic bending", "line protection", "stiffener peeling", "high temperature", or "bonding multilayer flex" into material direction, follow-up questions, risk checks, and product-library search hints.

## Core User Outcome

The user should move from "I can look up a code" to "I can listen to a customer and know what kind of FPC material problem this is." The software should teach the reasoning path, not only output a recommendation.

## Material Families

The advisor uses four main material families:

- PI stiffener: UBE / SKC / Kaneka-style PI stiffener, FR4 stiffener, stainless steel stiffener. Main role: local mechanical support for connector, pad, gold finger, soldering, and insertion areas.
- Coverlay / CVL: PI film plus adhesive, used as the flexible board solder-mask-like protection layer. Main role: line protection, insulation, anti-oxidation, bend-area protection.
- Pure adhesive / bonding sheet: epoxy or acrylic adhesive film, bondply, sheet adhesive. Main role: layer bonding, stiffener bonding, multilayer flex lamination, rigid-flex lamination.
- FCCL / base material: 2L FCCL, 3L FCCL, adhesiveless FCCL, Panasonic Felios-style high-end substrate. Main role: circuit base material, dimensional stability, bending reliability, heat resistance.

## Customer Intent Model

The advisor should classify a customer request into several dimensions:

- Application condition: dynamic bending, static bending, high temperature, high reliability, consumer electronics, automotive or industrial.
- Functional need: line protection, local support, layer bonding, base material selection, heat dissipation, insulation.
- Problem symptom: bubbling, delamination, glue overflow, insufficient lamination, window misalignment, warpage, stiffener peeling, pad peel, bending fracture.
- Selection constraints: PI thickness, adhesive thickness, width, copper type, total thickness, low overflow, dimensional stability, peel strength, solder resistance.
- Evidence need: TDS, MSDS, RoHS, SGS, IPC-related data, customer-ready report.

## Recommendation Output

For each customer input, the advisor returns:

- `primary_family`: the most likely material family.
- `secondary_families`: related families worth checking.
- `why`: short reasoning in sales-friendly Chinese.
- `questions`: follow-up questions to ask the customer.
- `risk_checks`: process/material risks to clarify before recommending.
- `search_terms`: product-library keywords or internal categories to search.
- `learning_topics`: concepts the user should review.
- `document_needs`: documents likely needed before customer communication.

Example:

Customer says: "客户说补强容易脱落，连接器位置插拔后翘起来。"

Expected direction:

- Primary family: PI stiffener / stiffener bonding.
- Related family: pure adhesive / bonding sheet.
- Ask: stiffener material, PI/FR4/steel, adhesive type, lamination temperature/pressure/time, surface treatment, peel strength requirement.
- Risk: bonding process, adhesive selection, stiffener thickness mismatch, customer handling after lamination.
- Search: 补强片, 纯胶, PI stiffener, bonding sheet.

## UI Design

Add a new "需求诊断" panel in the desktop workbench and a corresponding mobile tab or customer section block.

Desktop:

- Keep the dense workbench layout.
- Add a compact textarea/input labelled "客户需求 / 问题描述".
- Add quick chips for common intents: 动态弯折, 静态弯折, 保护线路, 贴补强, 层间粘结, 耐高温, 起泡, 分层, 溢胶, 补强脱落, 弯折断线.
- Show recommendation as a structured panel with primary material family, reasoning, follow-up questions, risk checks, and product-library search hints.
- Keep product library visible so recommended search terms can be clicked.

Mobile:

- Put the advisor inside the 客户 tab.
- Use a single textarea, quick chips, and stacked result sections.
- Avoid dense tables inside the advisor result.

## Data And Rules

Create a local rules file or Python module with deterministic rules. No cloud AI is required.

Initial rules should be keyword-based and transparent:

- "保护线路", "绝缘", "防氧化", "开窗", "覆盖" -> Coverlay.
- "补强", "连接器", "金手指", "插拔", "焊盘支撑", "硬度" -> PI stiffener.
- "粘结", "层间", "贴合", "压合", "纯胶", "bonding" -> pure adhesive / bonding sheet.
- "基材", "铜箔", "FCCL", "无胶", "尺寸稳定", "动态弯折" -> FCCL / base material.
- "起泡", "分层", "压不实" -> bonding/lamination risk checks.
- "溢胶", "流胶" -> adhesive / coverlay process checks.
- "弯折断线" -> dynamic bending, copper/base material, total thickness, neutral axis checks.

Rules may return multiple recommendations with scores. The UI should show the top recommendation and related families.

## API

Add:

- `GET /api/advice?q=` returns one recommendation payload.
- `GET /api/advice-presets` returns quick-chip presets and common customer problems.

Keep this independent from search so normal product lookup remains fast and stable.

## Testing

Add unit tests for:

- Line protection recommends Coverlay.
- Connector support/stiffener peeling recommends PI stiffener and pure adhesive as related.
- Layer bonding recommends pure adhesive.
- Dynamic bending recommends FCCL/base material and asks about bending cycle.
- Glue overflow returns adhesive/process risk checks.
- Empty input returns a helpful empty result, not an exception.

Add API tests for `/api/advice`.

Add browser smoke checks:

- Desktop: type "客户说补强脱落" and see PI 补强 + 纯胶 follow-up.
- Mobile: 客户 tab shows advisor and recommendation sections.

## Non-Goals

- No automatic final engineering judgment. The advisor teaches direction and questions, not a binding material approval.
- No cloud model or internet dependency in the first version.
- No quote generation or pricing logic.
- No replacement for official TDS/MSDS/IPC review.

## Success Criteria

- The user can paste or type a customer problem and get a clear material direction in under one second.
- The output explains why the recommendation was made.
- The output teaches what to ask the customer next.
- The advisor connects back to product-library search terms.
- Existing product search, learning status, and document flows continue to work.
