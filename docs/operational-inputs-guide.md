# Operational Inputs Guide

Keep quantities and planning periods consistent. Retain the source owner or quote for every entered value.

## Factory capacity template

One row per factory:
- Available capacity: units available for the stated capacity period.
- Available staff hours: available labour hours for the same period.
- Capacity period: for example, monthly or quarterly.
- Planning-period aligned: set to Yes only when capacity and staff hours are genuinely comparable to the workload horizon represented by this dataset; otherwise choose Unknown or No.
- Equipment status and staffing status: Ready, Not ready or Unknown.
- Production capability confirmed: Yes, No or Unknown.

The source project dates are unreliable and the dataset represents a historical aggregate rather than a defined planning period. Therefore capacity values should not be treated as comparable until the period alignment is explicitly established. Available capacity should be net of existing commitments and downtime.

## Product-factory compatibility template

One row for every product/factory pair (75 rows):
- Compatible: Yes, No or Unknown.
- Required staff hours: total staff hours for the product workload over the same validated planning period.
- Equipment compatible and production capability confirmed: Yes, No or Unknown.
- Required equipment and validation source: details and evidence.

Blank or Unknown values are not a compatibility pass.

## Road, freight and transit template

One row per product/factory pair:
- Average road distance (km): measured or routed lane distance.
- Average freight cost per order line: consistent currency and cost basis. Populate Freight Currency on every relevant lane; mixed or blank currency values are not compared.
- Average transit time (days): observed or carrier-quoted value for the named service. Populate Service Level consistently for all compared lanes; values from different service levels are not compared.
- Source / carrier quote and quote date: source and freshness.

The app applies these values only when all current and selected product/factory lane values required by the comparison are present. It never substitutes straight-line distance for road distance or invents costs or times.

## Verified dates template

Populate verified order/ship dates and correction source only after checking an authoritative source system. Do not add a guessed offset or substitute a plausible-looking year.
