# KPI Framework

To measure the success of the AI-Driven Procurement Simulator, we will track the following Key Performance Indicators (KPIs):

## 1. Unit Procurement Cost (₹ / Kg)
* **Definition:** The blended, landed cost of acquiring one kilogram of a raw material, including base price, freight, and quality deductions.
* **Formula:** (Total Amount Paid to Suppliers + Total Freight Costs) / Total Acceptable Quantity Received.
* **Target:** 4-6% reduction across high-volume categories.
* **Measurement Method:** Extracted monthly from ERP purchasing ledgers.
* **Baseline:** Historical 12-month average for specific commodities (e.g., baseline for Sugar: ₹42/kg).

## 2. Stockout Probability / Incidence (%)
* **Definition:** The frequency with which production lines face material shortages due to delayed deliveries or short shipments.
* **Formula:** (Number of Days with Material Stockouts / Total Production Days) * 100.
* **Target:** Reduce by 20% relative to baseline.
* **Measurement Method:** Tracking downtime logs from the manufacturing execution system (MES).
* **Baseline:** Current plant average (e.g., 5% stockout rate per month).

## 3. Perishable Wastage Rate (%)
* **Definition:** The percentage of procured raw materials that expire or spoil before being consumed in production.
* **Formula:** (Value of Expired Raw Materials in ₹ / Total Value of Raw Materials Procured in ₹) * 100.
* **Target:** Reduce to < 2% for semi-perishables (flour) and < 5% for highly perishables (spices).
* **Measurement Method:** Inventory write-off reports in warehouse management systems.
* **Baseline:** Current wastage tracking (e.g., 8-10% for fresh spices).

## 4. Supplier Risk Score (0-100)
* **Definition:** A composite metric evaluating a supplier's historical performance based on on-time delivery (OTIF) and quality pass rates.
* **Formula:** Weighted average of (On-Time Delivery % * 0.6) + (QC Pass % * 0.4).
* **Target:** Minimum average portfolio score of 85/100.
* **Measurement Method:** Calculated by the AI engine continuously based on incoming GRN (Goods Receipt Note) and QC data.
* **Baseline:** Manual grading; currently unquantified across the long-tail of suppliers.

## 5. Service Level / Order Fulfillment (%)
* **Definition:** The percentage of the procurement team's SLA met internally to the production department.
* **Formula:** (Orders Delivered On Time to Plant / Total Internal Material Requisitions) * 100.
* **Target:** > 95%.
* **Measurement Method:** Internal supply chain performance dashboards.
* **Baseline:** Current service levels (typically around 88-90%).
