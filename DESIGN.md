# Design

## Visual Direction

Dense local business workbench with a light neutral background, white data panels, dark readable text, and a restrained teal accent inherited from the existing shipment dashboard family.

## Typography

Use `"Microsoft YaHei", "Segoe UI", system-ui, sans-serif`. Product UI uses fixed font sizes: 12px metadata, 13px compact table text, 14px body text, 16px section headings, and 22-26px screen headings.

## Color Tokens

- Background: `#f3f7f7`
- Sidebar: `#eaf3f2`
- Surface: `#ffffff`
- Surface Muted: `#f5f8f8`
- Ink: `#142629`
- Muted Ink: `#607174`
- Border: `#d2e1e2`
- Accent: `#087f8c`
- Accent Dark: `#05616a`
- Accent Soft: `#dff3f5`
- Warning Surface: `#fff9eb`
- Warning Ink: `#8a5b13`
- Error Surface: `#fff5f4`
- Error Ink: `#b42318`

## Components

- Sidebar navigation with stable icon vocabulary.
- Global command bar with search, filter, sync, and export actions.
- Product identity card.
- Inventory movement card.
- Document status matrix.
- Learning explanation card.
- Sales Q&A card.
- Next action card.
- Dense product table.
- Mobile segmented tabs: 产品, 学习, 资料, 客户.

## Layout

Desktop uses a two-column shell: left sidebar and main workbench. The main workbench uses a command bar, three-column primary grid, three-card insight strip, and dense table. Mobile collapses to top bar, search, segmented tabs, and one stacked content panel per tab.

## States

- Empty: explain that the user should import inventory workbooks or document folders.
- Loading: use inline skeleton rows and disabled buttons.
- Warning: show amber badges for uncertain document links or unparsed specs.
- Error: show exact missing sheet, missing column, unreadable archive, or missing file.
- Success: show linked document counts, learning progress, and product data immediately.

