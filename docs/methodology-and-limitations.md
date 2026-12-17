# Methodology and Limitations

## Study design

This repository presents an exploratory internship case study using an order-line dataset supplied for the Nassau Candy Distributor project. The goal is to screen potential product-to-factory allocation changes using recorded demand and customer geography.

## Analysis workflow

1. Inspect dataset dimensions, field names, data types, identifiers, totals, and date ranges.
2. Summarize sales, units, gross profit, cost, products, and customers.
3. Aggregate business measures to the product level.
4. Explore K-Means segmentation on standardized product-level measures.
5. Estimate geographic distance from available customer coordinates to five project-specified factory coordinates.
6. Compare the current allocation with one controlled scenario that moves three products from Lot's O' Nuts to Secret Factory.
7. Review record-level outcomes and the resulting factory workload shift.

## Distance measure

The Haversine formula estimates great-circle distance between latitude/longitude points. It is useful for spatial screening but does not model road networks, carrier routes, borders, terrain, travel time, or shipment cost.

## Reported scenario

The latest scenario summary records 10,194 order lines. It reassigns 5,692 lines; 3,760 have a lower estimated straight-line distance and 1,932 have a higher estimated distance. Aggregate estimated distance changes from approximately 20,468,008 km to 16,922,779 km, a modelled difference of approximately 3,545,229 km (17.32%).

The difference is a sum of estimated straight-line distances across order-line records. It is not a measured reduction in truck kilometres, freight expenditure, delivery time, fuel, or emissions.

## Operational feasibility

The scenario changes Secret Factory's assigned volume from 884 to 22,296 units (+21,412 units, approximately +2,422.17%). Actual capacity is missing for every factory. No implementation recommendation should be made until capacity, equipment, staffing, production capability, product compatibility, minimum order quantities, inventory, production cost, transport rates, route data, and service constraints are verified.

## Data-quality constraints

- 655 customer locations were geocoded: 632 using postal-level information and 23 using city-level fallback.
- City-centroid and broad postal-code matches are approximate.
- Order dates fall in 2024–2025, while ship dates fall in 2026–2030.
- Calculated date intervals range from 904 to 1,642 days, so the available dates are not suitable for reliable lead-time prediction.
- The clustering analysis has 15 product-level observations and is exploratory. Saved and rerun cluster sizes differed, so cluster counts should not be reported until a single reproducible run is documented.
- Factory locations and product-to-factory mappings are project-specified assumptions and require confirmation.
- Project-defined ranking weights and scenario rules are screening choices, not validated optimization objectives.

## Interpretation

Treat all geographic recommendations as candidates for further analysis. A full operational model should optimize a validated objective such as total logistics cost and service performance under real production, capacity, and distribution constraints.
