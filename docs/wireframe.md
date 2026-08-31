# Wireframes: AI-Driven Procurement Simulator

## Overview
The application consists of three main modules visible on a single dashboard:
1. Input Panel (Left)
2. Recommendation Card & Baseline Comparison (Center)
3. "What-If" Scenario Sliders (Right)

---

## 1. UI Layout (Mermaid Block Diagram)

```mermaid
block-beta
  columns 3
  InputPanel["Input Parameters \n (SKU, Qty, Inventory)"]
  Recommendation["AI Recommendation \n (Supplier Split, Cost)"]
  WhatIf["What-If Scenarios \n (Sliders)"]
  
  style InputPanel fill:#f4f4f4,stroke:#333
  style Recommendation fill:#e6f7ff,stroke:#333
  style WhatIf fill:#fff2e6,stroke:#333
```

---

## 2. Text / ASCII Wireframes

### A. Input Panel
```text
=================================================
| PROCUREMENT PARAMETERS                        |
=================================================
| SKU Selection: [ Milk Powder (180d shelf) v ] |
| Req. Quantity: [ 10,000 ] Kg                  |
| Curr Inventory:[  2,500 ] Kg                  |
| Delivery Hrz:  [ Next 7 Days                ] |
|                                               |
| [ RUN OPTIMIZATION ENGINE ]                   |
=================================================
```

### B. Recommendation Card vs. Baseline
```text
================================================================================
| SIMULATION RESULTS                                                           |
================================================================================
|           BASELINE (Cheapest Single Vendor)  |    AI OPTIMIZED (Split)       |
|----------------------------------------------|-------------------------------|
| Strategy: 100% from Supplier A               | Strategy: 70% A / 30% B       |
|                                              |                               |
| Cost/Kg : ₹ 315.00                           | Cost/Kg : ₹ 318.50            |
| Risk Scr: 65 / 100 (High delay risk)         | Risk Scr: 88 / 100 (Safe)     |
| Wastage : ~150 Kg (Volume too high)          | Wastage : 0 Kg (Optimal qty)  |
|----------------------------------------------|-------------------------------|
| Net Est. Loss: ₹ 47,250 (due to spoilage)    | Net Est. Loss: ₹ 0            |
|                                              |                               |
| [ OVERRIDE & BUY ]                           | [ APPROVE & GENERATE POs ]    |
================================================================================
```

### C. What-If Scenario Comparison (Sliders)
```text
=================================================
| WHAT-IF SIMULATOR                             |
=================================================
| Market Price Shock (Supplier A):              |
| -[======o-------------]+ (+15% ₹)             |
|                                               |
| Plant Demand Surge:                           |
| -[===o----------------]+ (+5% Volume)         |
|                                               |
| Traffic/Weather Delay Risk:                   |
| -[=========o----------]+ (High Risk)          |
|                                               |
| >> Dynamic Output Update:                     |
| Recommended Split shifts to:                  |
| 50% Supplier A / 50% Supplier B               |
=================================================
```

## 3. Workflow Interactions
1. User inputs details for `Wheat Flour (90 days)` on the left.
2. AI automatically runs the baseline vs. optimized comparison.
3. User notices the AI recommends paying slightly more to a local supplier (Supplier B).
4. User drags the "Traffic/Weather Delay Risk" slider to "Low".
5. The UI recalculates in real-time, shifting the allocation back to 100% Supplier A, proving to the user that the AI was specifically hedging against bad weather.
