# Product Requirements Document (PRD)
**Product Name:** SmartProcure AI Simulator
**Target Market:** Food & Beverage Manufacturers in India

## 1. Executive Summary
SmartProcure AI is an AI-driven decision intelligence tool and "What-If" simulator for food industry procurement teams. It optimizes complex purchasing decisions by balancing volatile ₹ pricing, strict shelf-life constraints (e.g., 30 days for spices, 365 days for oils), and supplier reliability, ultimately recommending optimal order quantities and supplier splits.

## 2. User Personas
* **Category Manager (Primary User):** Needs to make daily/weekly buying decisions. Seeks cost savings and risk mitigation.
* **Procurement Head (Secondary User):** Needs high-level visibility into strategy, risk exposure, and KPI improvements.

## 3. Problem Definition
Food procurement is highly complex due to perishable inventory, fluctuating commodity prices, and unreliable logistics. Manual spreadsheet-based planning leads to sub-optimal purchasing—either over-ordering (causing spoilage) or under-ordering (causing stockouts).

## 4. User Journeys (Scenarios)

### Scenario A: The Shelf-Life Dilemma (Fresh Spices)
1. **Trigger:** Inventory of Coriander Powder is reaching the reorder point.
2. **Action:** User opens SmartProcure. The system identifies 3 suppliers. Supplier A offers a massive discount for 5 tons.
3. **AI Intervention:** The Simulator flags that plant consumption is only 1.5 tons/month. Since shelf life is 60 days, buying 5 tons will lead to 2 tons of wastage.
4. **Resolution:** AI recommends buying 3 tons from Supplier B (slightly higher rate, but no wastage), maximizing net ROI.

### Scenario B: Risk Hedging (Milk Powder)
1. **Trigger:** Monsoon season begins; transport delays are expected.
2. **Action:** User inputs a requirement for 10 tons of Skimmed Milk Powder (SMP).
3. **AI Intervention:** AI drops the reliability score of Supplier X (usually cheap, but relies on bad state highways). 
4. **Resolution:** System recommends an 80/20 split: 8 tons from Supplier Y (national player, safe route) and 2 tons from Supplier Z (local backup).

### Scenario C: Strategic Price Lock (Cooking Oil)
1. **Trigger:** Global palm oil index drops unexpectedly.
2. **Action:** AI triggers an alert suggesting a bulk buy of Palm Oil.
3. **AI Intervention:** Simulator proves that buying 3 months of stock now, despite warehousing costs, saves ₹150,000 compared to spot buying over the next quarter (shelf life is 365 days, so no spoilage risk).

## 5. Functional Requirements
* **Input Layer:** Ability to input SKU, Required Quantity, Current Inventory, Max Warehouse Capacity, and Target Delivery Horizon.
* **Processing Engine:** Optimization algorithm calculating cost vs. risk vs. expiry.
* **Simulation Engine:** "What-If" sliders to adjust variables (e.g., "What if demand spikes by 20%?").
* **Output/Recommendations:** Side-by-side comparison of AI recommended strategy vs. single-supplier baseline.

## 6. Non-Functional Requirements
* **Latency:** Simulator recalculations must happen < 2 seconds.
* **Localization:** All currency in INR (₹). Quantities in Kg/Tons.
* **Integration Readiness:** Data schema must be compatible with standard ERPs (SAP/Oracle) via API (future phase).

## 7. Assumptions & Constraints
* **Assumptions:** Users have access to somewhat accurate historical consumption data. Supplier pricing is available digitally (or inputted manually).
* **Constraints:** Must not overwhelm the user with overly complex math; UI must be intuitive. 

## 8. Success Metrics
See `kpi_framework.md` (Procurement Cost savings, Stockout Reduction, Wastage Reduction).

## 9. Scope
* **In Scope for MVP:** Core recommendation engine, manual data entry/CSV upload for inventory and supplier rates, UI with What-If simulator, 5 target SKUs (Milk Powder, Spices, Oils, Sugar, Wheat).
* **Out of Scope for MVP:** Direct ERP API integration, automated PO generation, mobile application.

## 10. Risks
* **Data Quality Risk:** Garbage in, garbage out. If plant inventory isn't accurate, AI recommendations will fail.
* **User Adoption Risk:** Buyers may ignore AI out of habit or distrust. Mitigation: Emphasize the "What-If" simulator to build trust by proving the math.
