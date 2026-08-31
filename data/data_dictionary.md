# Data Dictionary: Procurement Decision Intelligence

## 1. SKUs (`skus.csv`)
| Column | Type | Description |
|--------|------|-------------|
| `sku_id` | String | Unique identifier for the SKU (e.g., SKU001) |
| `name` | String | Name of the food item (e.g., Milk Powder, Turmeric) |
| `category` | String | Category (Spices, Grains, Oils, Dairy, etc.) |
| `shelf_life_days` | Integer | Shelf life of the product in days (7 to 365) |
| `unit` | String | Unit of measurement (kg, liter, etc.) |

## 2. Suppliers (`suppliers.csv`)
| Column | Type | Description |
|--------|------|-------------|
| `supplier_id` | String | Unique identifier for the supplier (e.g., SUP001) |
| `name` | String | Name of the supplier |
| `location` | String | Base location/state of the supplier |
| `reliability_tier` | String | Tier denoting reliability: High, Medium, Low |
| `capacity` | Integer | Maximum daily supply capacity (in base units) |

## 3. Plants (`plants.csv`)
| Column | Type | Description |
|--------|------|-------------|
| `plant_id` | String | Unique identifier for the manufacturing plant (e.g., PLT001) |
| `name` | String | Plant name |
| `location` | String | City where the plant is located (Delhi, Mumbai, Bangalore, Chennai, Kolkata) |

## 4. Supplier-SKU Mapping (`supplier_sku_mapping.csv`)
| Column | Type | Description |
|--------|------|-------------|
| `supplier_id` | String | Foreign key to Suppliers |
| `sku_id` | String | Foreign key to SKUs |

## 5. Purchase Orders (`purchase_orders.csv`)
| Column | Type | Description |
|--------|------|-------------|
| `po_id` | String | Unique Purchase Order ID |
| `date` | Date | Date the order was placed |
| `sku_id` | String | Foreign key to SKUs |
| `supplier_id` | String | Foreign key to Suppliers |
| `plant_id` | String | Foreign key to Plants |
| `quantity` | Float | Ordered quantity |
| `price_per_unit` | Float | Price per unit in ₹ |
| `total_amount` | Float | quantity * price_per_unit |
| `expected_delivery_date`| Date | Promised delivery date by the supplier |

## 6. Daily Demand (`daily_demand.csv`)
| Column | Type | Description |
|--------|------|-------------|
| `date` | Date | Demand date |
| `plant_id` | String | Foreign key to Plants |
| `sku_id` | String | Foreign key to SKUs |
| `demand_quantity` | Float | Quantity demanded by the plant for production |

## 7. Price History (`price_history.csv`)
| Column | Type | Description |
|--------|------|-------------|
| `date` | Date | Date of the price quote |
| `sku_id` | String | Foreign key to SKUs |
| `supplier_id` | String | Foreign key to Suppliers |
| `price` | Float | Quoted price per unit in ₹ |

## 8. Delivery Performance (`delivery_performance.csv`)
| Column | Type | Description |
|--------|------|-------------|
| `po_id` | String | Foreign key to PurchaseOrders |
| `actual_delivery_date`| Date | Actual date the PO was delivered |
| `lead_time_days` | Integer | actual_delivery_date - PO date |
| `delay_days` | Integer | actual_delivery_date - expected_delivery_date (0 if early/on-time) |
| `on_time_flag` | Integer | 1 if delivered <= expected_delivery_date, else 0 |

## 9. Quality Inspection (`quality_inspections.csv`)
| Column | Type | Description |
|--------|------|-------------|
| `po_id` | String | Foreign key to PurchaseOrders |
| `inspection_date` | Date | Date of quality check |
| `total_quantity` | Float | Total quantity received |
| `rejected_quantity` | Float | Quantity failing quality checks |
| `rejection_rate` | Float | rejected_quantity / total_quantity |

## 10. Inventory Snapshots (`inventory_snapshots.csv`)
| Column | Type | Description |
|--------|------|-------------|
| `date` | Date | Date of the snapshot (end of day) |
| `plant_id` | String | Foreign key to Plants |
| `sku_id` | String | Foreign key to SKUs |
| `closing_balance` | Float | Usable inventory at hand |
| `wastage_quantity` | Float | Inventory discarded due to expiry/damage |
