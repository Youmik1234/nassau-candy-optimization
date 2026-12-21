# Data, Privacy and Reproducibility

## Public repository contents

The public repository contains only aggregate outputs needed by the dashboard:
- Product-by-factory average and total distance matrix (15 products × 5 factories).
- Product-level aggregate order lines, unique orders, units, sales, gross profit and cost.
- Aggregate customer-cluster profiles only.
- Date-quality and geocoding-coverage summaries.
- Blank templates for capacity, compatibility, route/freight/transit data and verified dates.

## Excluded source data

The source CSV includes customer names, customer IDs, city/state/postal details and other order-level information. Raw order rows, personal identifiers, address details, postal codes, customer-level coordinates and individual customer cluster assignments are intentionally excluded from this public repository. Do not upload the raw CSV or intermediate geocoding tables to GitHub or a public dashboard.

The dashboard downloads product/factory scenario aggregates, not customer-level or order-row extracts.

## Coordinate precision

U.S. ZIP codes and Canadian three-character FSAs are mapped to postal-area centroids. They are approximations and must not be presented as exact addresses, rooftop geocodes or delivery endpoints.

## Reproduction

The aggregate matrix was produced from the privately supplied order-line data and cited postal-area centroid lookups. Reproduction requires an authorized private copy of the source data and those lookup references.

## Responsible use

All scenarios are preliminary. Verify factory coordinates, current assignments, capacity, staff, equipment, compatibility, inventory, MOQ, quality, service level, route distances and freight costs with authorized data owners before operational use.
