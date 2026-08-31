```mermaid
erDiagram
    SKU {
        string sku_id PK
        string name
        string category
        int shelf_life_days
        string unit
    }
    
    SUPPLIER {
        string supplier_id PK
        string name
        string location
        string reliability_tier
        int capacity
    }
    
    PLANT {
        string plant_id PK
        string name
        string location
    }

    SUPPLIER_SKU_MAPPING {
        string supplier_id FK
        string sku_id FK
    }

    PURCHASE_ORDER {
        string po_id PK
        date date
        string sku_id FK
        string supplier_id FK
        string plant_id FK
        float quantity
        float price_per_unit
        float total_amount
        date expected_delivery_date
    }

    DAILY_DEMAND {
        date date PK
        string plant_id FK
        string sku_id FK
        float demand_quantity
    }

    PRICE_HISTORY {
        date date PK
        string sku_id FK
        string supplier_id FK
        float price
    }

    DELIVERY_PERFORMANCE {
        string po_id FK
        date actual_delivery_date
        int lead_time_days
        int delay_days
        int on_time_flag
    }

    QUALITY_INSPECTION {
        string po_id FK
        date inspection_date
        float total_quantity
        float rejected_quantity
        float rejection_rate
    }

    INVENTORY_SNAPSHOT {
        date date PK
        string plant_id FK
        string sku_id FK
        float closing_balance
        float wastage_quantity
    }

    %% Relationships
    SKU ||--o{ SUPPLIER_SKU_MAPPING : "supplied by"
    SUPPLIER ||--o{ SUPPLIER_SKU_MAPPING : "supplies"
    
    SKU ||--o{ PURCHASE_ORDER : "ordered in"
    SUPPLIER ||--o{ PURCHASE_ORDER : "receives"
    PLANT ||--o{ PURCHASE_ORDER : "places"
    
    PLANT ||--o{ DAILY_DEMAND : "generates"
    SKU ||--o{ DAILY_DEMAND : "has"
    
    SKU ||--o{ PRICE_HISTORY : "priced at"
    SUPPLIER ||--o{ PRICE_HISTORY : "sets"
    
    PURCHASE_ORDER ||--|| DELIVERY_PERFORMANCE : "tracked via"
    PURCHASE_ORDER ||--|| QUALITY_INSPECTION : "inspected via"
    
    PLANT ||--o{ INVENTORY_SNAPSHOT : "holds"
    SKU ||--o{ INVENTORY_SNAPSHOT : "recorded in"
```
