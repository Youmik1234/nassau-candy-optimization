# Nassau Candy: Updated Methodology and Limitations

## What changed

The simulator now supports all 15 products and all five factories. Every product can be assigned to any factory, with automatic recalculation.

The engine calculates current and proposed aggregate straight-line distance from the complete product/factory matrix, weighted by order-line counts. It recalculates factory workloads in order-line records and units and checks that workload is conserved after reassignment.

## Source data and scope

- 10,194 order-line records; 8,549 unique order IDs (not the same as line count).
- 5,044 customers, 15 products and five project-specified factory locations.
- 38,654 units; sales $141,783.63; gross profit $93,442.80; cost $48,340.83.
- 655 distinct customer-location tuples mapped to postal-area centroids: 631 U.S. ZIP codes and 23 Canadian three-character Forward Sortation Areas (FSAs). One U.S. ZIP appears in two source location tuples.

Raw order rows, customer names, IDs, addresses, postal codes and row-level coordinates are excluded from this public repository.

## Geographic method

Each source customer-location tuple was mapped to a ZIP/FSA area centroid. The centroid was compared with each factory using the Haversine formula and Earth radius 6,371.0088 km. Distances were aggregated by product and factory, weighted by order-line counts.

This is a postal-area-centroid great-circle estimate. It is not a road distance, carrier route, travel time, shipment cost, fuel or emissions measure. Centroids are not exact delivery addresses. Factory coordinates and current product-to-factory mappings are project inputs requiring business confirmation.

## Recalculated scenarios

| Scenario | Aggregate centroid-based distance | Estimated reduction vs current |
|---|---:|---:|
| Current assignments | 20,480,635.06 km | — |
| Reference three-product scenario | 16,937,047.05 km | 17.30% |
| Every product at its nearest centroid-based factory | 15,498,947.18 km | 24.32% |

The reference scenario moves three products from Lot's O' Nuts to Secret Factory: Wonka Bar -Scrumdiddlyumptious, Wonka Bar - Nutty Crunch Surprise and Wonka Bar - Fudge Mallows. It changes 5,692 order-line records and 21,412 units.

The all-nearest scenario is a theoretical geographic benchmark. It ignores factory capacity, equipment, staff, production capability, product compatibility, inventory, minimum order quantities, quality controls, service requirements and carrier costs. It is not an approved operating plan.

These values replace earlier estimates produced using a different or less fully documented location calculation. Differences from historical presentation figures are expected because the postal-area centroid mapping and distance matrix have now been rebuilt consistently.

## Simulator and operational inputs

The simulator supports all product/factory choices. It displays aggregate distance, per-product distance changes, order-line workload and units by factory. Optional inputs can include:
- Factory capacity and staff-hour availability for a clearly stated planning period.
- Equipment readiness and production capability.
- Product/factory compatibility.
- Road distance, freight cost and transit time from verified route/carrier sources.

Inputs are blank or Unknown by default. Unknown values are never treated as feasible. Capacity is only compared when the user confirms that its planning period is aligned with the workload horizon. Road/freight/time measures are used only when current and selected lane coverage is complete. A passing screen is not business approval; inventory, MOQ, quality and service constraints still require validation.

## Clustering

Product-level K-Means uses only 15 product observations and remains exploratory. A supplementary K-Means analysis used 5,044 aggregated customer profiles with log1p-transformed order-line count, unique orders, units, sales, gross profit and product diversity; StandardScaler; and k=2, random_state=42, n_init=20. The resulting silhouette score is 0.5363. Only aggregate cluster profiles are published; no customer IDs or assignments are exposed. This remains exploratory, not a validated segmentation policy.

## Date quality and lead-time analysis

Order dates parse from 2024-01-02 to 2025-12-31; ship dates parse from 2026-06-30 to 2030-06-28. Every one of the 10,194 calculated intervals is 904–1,642 days (mean 1,320.84 days). These are not credible shipment lead times.

No dates have been shifted, guessed or synthetically corrected. The application does not use these values for lead-time modelling, predictions, SLA claims or time-based recommendations. The correction template must be completed from an authoritative source system before date-derived analysis is reconsidered.

## Remaining inputs needed for operational use

1. Road/carrier route distance for each product/factory lane.
2. Freight charges and their charging basis/currency.
3. Actual or carrier-quoted transit times and the service level.
4. Factory capacity, utilization and staffing for a defined planning horizon.
5. Equipment readiness, product capability and product/factory compatibility.
6. Inventory, production lead time, MOQ, quality and customer-service constraints.
7. Corrected order, dispatch, ship and delivery timestamps from the source system.

## Geocoding provenance

- U.S. ZIP centroid reference: [ReadyAPIs curated U.S. ZIP dataset](https://github.com/ReadyAPIs-com/curated-us-zips).
- Canadian FSA centroid reference: [bounspra/postalcodes-ca](https://github.com/bounspra/postalcodes-ca), using its CA.tsv postal-area centroid data.

This project is a geographic screening and what-if decision-support prototype—not a fully constrained network optimizer.
