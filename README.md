Factory Reallocation & Shipping Optimization Recommendation System for Nassau Candy Distributor

### Data-Driven Factory Reallocation and Transportation Cost Optimization

## 📌 Project Overview

This project focuses on analysing sales, profitability, geographical distribution and factory allocation to identify opportunities for improving supply chain efficiency.

Using Python, Pandas, NumPy and data visualization techniques, the project evaluates customer locations, calculates distances between customers and factories, identifies the nearest alternative factories and estimates potential transportation cost savings.

The ultimate goal is to support better business decisions through data-driven factory allocation and transportation optimization.

## 🎯 Project Objectives

- Analyse overall sales, profit and order performance.
- Identify the most profitable regions and shipping modes.
- Evaluate factory-wise and product-wise performance.
- Analyse geographical distribution of customers.
- Calculate distances between customer locations and factories.
- Identify alternative factories that could reduce transportation distances.
- Estimate potential transportation cost savings.
- Develop business recommendations for factory reallocation.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Data analysis and processing |
| Pandas | Data cleaning and manipulation |
| NumPy | Numerical calculations |
| Matplotlib | Data visualization |
| Seaborn | Statistical visualization |
| Geographical Coordinates | Distance calculations |
| Google Colab | Development environment |

## 📊 Project Workflow

### 1. Data Cleaning and Preparation
- Inspected the dataset and its structure.
- Handled missing factory assignments.
- Cleaned postal codes.
- Prepared customer geographical information.
- Validated the dataset before analysis.

### 2. Exploratory Data Analysis (EDA)
- Analysed sales and profit by shipping mode.
- Evaluated regional sales and profitability.
- Compared factory performance.
- Examined product-wise sales and profit.
- Studied customer demand across regions.

### 3. Geographical Analysis
- Identified customer locations using postal codes.
- Processed geographical coordinates.
- Integrated Canadian postal-code coordinates.
- Achieved 100% customer coordinate coverage.
- Calculated distances between customers and all five factories.

### 4. Factory Distance Optimization
- Identified the nearest factory for each customer record.
- Compared current factory distances against alternative factory distances.
- Calculated potential distance savings.
- Measured potential distance reduction percentages.
- Identified products with significant optimization opportunities.

### 5. Financial Impact Analysis
- Configured transportation cost assumptions.
- Estimated transportation savings using shipment-based distance calculations.
- Evaluated potential financial improvements.
- Compared factory-wise financial impact.

### 6. Final Factory Optimization
- Evaluated factory compatibility.
- Ranked product reallocation opportunities.
- Identified opportunities requiring business approval.
- Identified products that should retain their existing factory assignments.
- Developed a final optimization summary.

## 🔍 Key Project Findings

| Metric | Result |
|---|---:|
| Total Dataset Records | 10,194 |
| Unique Products | 15 |
| Factories Analysed | 5 |
| Customer Coordinate Coverage | 100% |
| Product-Factory Opportunities | 57 |
| Potential Reallocation Opportunities | 49 |
| Retain Current Factory Opportunities | 8 |

### Important Business Insights

- Factory allocation can significantly influence transportation distances.
- Several products have opportunities for reduced transportation distances through alternative factory assignments.
- High-volume Wonka Bar products represent important opportunities for transportation optimization.
- Geographical proximity can help improve factory allocation decisions.
- Business approval and factory compatibility must be considered before implementing any proposed reallocation.

## 💰 Financial Assumptions

The financial analysis uses the following assumptions:

- Transportation cost per kilometre: 1.0 cost unit.
- Trips per order: 1.
- Estimated transportation savings are calculated using shipment-based distance differences.
- Proposed reallocations are subject to operational and business approval.

**Note:** Financial savings are estimates based on the configured assumptions and should not be interpreted as confirmed realized savings.

## 📈 Visualizations

The project includes visualizations covering:

- Sales by shipping mode.
- Factory-wise sales performance.
- Regional sales and profitability.
- Product demand across customer regions.
- Factory sales across customer regions.
- Customer distribution by nearest factory.
- Potential factory distance savings by product.
- Top factory reallocation opportunities based on estimated shipment savings.

## 💡 Business Recommendations

1. Prioritize high-volume products with significant estimated transportation savings.
2. Evaluate alternative factory assignments to reduce transportation distances.
3. Consider factory capacity and production compatibility before reallocating products.
4. Validate estimated financial benefits before implementation.
5. Continuously monitor transportation expenses and factory performance.

## 🏁 Conclusion

This project demonstrates how data analytics and geographical analysis can help identify supply chain inefficiencies and potential factory reallocation opportunities.

By combining exploratory data analysis, distance calculations, financial estimation and business optimization, the project provides a data-driven approach to improving transportation efficiency and supporting strategic factory allocation decisions.

The findings can help businesses evaluate alternative factory assignments, reduce unnecessary transportation distances and make more informed operational decisions.

---

**Developed using Python | Google Colab | Data Analytics | Supply Chain Optimization**
