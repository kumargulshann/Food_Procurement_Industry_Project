# Procurement Workflow

## 1. Current State Workflow
The existing process is highly manual, reactive, and siloed.

```mermaid
graph TD
    A[Production Planning] -->|Monthly MRP| B(Demand Sent to Procurement)
    B --> C{Check Inventory}
    C -->|Stock Low| D[Procurement Planner]
    C -->|Stock OK| E[Wait]
    D --> F[Check ERP for Suppliers]
    F --> G[Call/WhatsApp for Current Rates]
    G --> H{Manual Decision}
    H -->|Choose Supplier A| I[Create PO in ERP]
    H -->|Choose Supplier B| I
    I --> J[Wait for Delivery]
    J --> K[QC Gate Check]
    K -->|Pass| L[Into Production]
    K -->|Fail| M[Reject/Return]
    
    style H fill:#f99,stroke:#333,stroke-width:2px
    style G fill:#f99,stroke:#333,stroke-width:2px
```
*Current State Pain Points:* The manual decision (H) relies purely on gut feel and static spreadsheets. Planners often choose a single supplier based on lowest quote, ignoring risk of delay or historical QC failures.

## 2. Future State Workflow (AI-Driven)
The future state integrates an AI decision intelligence layer that optimizes the "What, When, How Much, and From Whom" continuously.

```mermaid
graph TD
    A[Real-Time Production Demand] --> B((AI Decision Engine))
    C[Current Inventory & Expiry Data] --> B
    D[Live Market Prices ₹] --> B
    E[Supplier Risk Profiles] --> B
    
    B --> F{AI Recommendation Gate}
    F -->|Optimized Split| G[Simulate What-If Scenarios]
    G -->|Scenario 1: Lowest Cost| H[Review KPIs]
    G -->|Scenario 2: Lowest Risk| H
    G -->|Scenario 3: Balanced| H
    
    H --> I[Category Manager Approves]
    I --> J[Auto-Generate POs in ERP]
    
    J --> K[Delivery & Logistics Tracking]
    K --> L[QC Gate Check]
    L --> M[Post-Delivery Feedback Loop]
    M -->|Update Supplier Score| E
    
    style B fill:#9f9,stroke:#333,stroke-width:2px
    style F fill:#9f9,stroke:#333,stroke-width:2px
    style G fill:#9f9,stroke:#333,stroke-width:2px
```

## 3. Intervention Points for AI
* **Dynamic Safety Stock:** AI adjusts safety stock limits based on real-time seasonality (e.g., higher buffer for milk powder during monsoons due to transport delays).
* **Multi-Supplier Split:** Instead of routing 100% of an order to Supplier A, AI might recommend 70% to A (cheaper) and 30% to B (faster/more reliable) to hedge risk.
* **Shelf-Life Optimization:** AI prevents ordering 10 tons of Wheat Flour if the consumption rate implies 2 tons will cross the 90-day expiry threshold.
