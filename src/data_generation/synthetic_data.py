import os
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from pathlib import Path

# Set up paths and seed
np.random.seed(42)
OUTPUT_DIR = Path(__file__).resolve().parents[2] / "data" / "raw"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# 1. Base Configurations
START_DATE = datetime(2024, 1, 1)
END_DATE = datetime(2025, 12, 31)
date_range = pd.date_range(start=START_DATE, end=END_DATE)

sku_data = [
    ('SKU001', 'Milk Powder', 'Dairy', 180, 'kg', 300),
    ('SKU002', 'Turmeric', 'Spices', 365, 'kg', 150),
    ('SKU003', 'Cumin', 'Spices', 365, 'kg', 250),
    ('SKU004', 'Wheat Flour', 'Grains', 90, 'kg', 40),
    ('SKU005', 'Basmati Rice', 'Grains', 365, 'kg', 80),
    ('SKU006', 'Refined Sugar', 'Essentials', 365, 'kg', 45),
    ('SKU007', 'Palm Oil', 'Oils', 180, 'liter', 110),
    ('SKU008', 'Mustard Oil', 'Oils', 180, 'liter', 140),
    ('SKU009', 'Iodized Salt', 'Essentials', 365, 'kg', 20),
    ('SKU010', 'Black Pepper', 'Spices', 365, 'kg', 600),
    ('SKU011', 'Red Chilli Powder', 'Spices', 365, 'kg', 200),
    ('SKU012', 'Coriander Seeds', 'Spices', 365, 'kg', 120),
    ('SKU013', 'Cardamom', 'Spices', 365, 'kg', 1500),
    ('SKU014', 'Cloves', 'Spices', 365, 'kg', 800),
    ('SKU015', 'Cinnamon', 'Spices', 365, 'kg', 400),
    ('SKU016', 'Toor Dal', 'Pulses', 240, 'kg', 130),
    ('SKU017', 'Moong Dal', 'Pulses', 240, 'kg', 110),
    ('SKU018', 'Chana Dal', 'Pulses', 240, 'kg', 90),
    ('SKU019', 'Cashews', 'Nuts', 180, 'kg', 850),
    ('SKU020', 'Almonds', 'Nuts', 180, 'kg', 750)
]

skus_df = pd.DataFrame(sku_data, columns=['sku_id', 'name', 'category', 'shelf_life_days', 'unit', 'base_price'])
skus_df.drop(columns=['base_price']).to_csv(os.path.join(OUTPUT_DIR, 'skus.csv'), index=False)

supplier_data = [
    ('SUP001', 'Kisan Agro', 'Punjab', 'High', 5000),
    ('SUP002', 'Deccan Spices', 'Kerala', 'High', 3000),
    ('SUP003', 'Gujarat Oils', 'Gujarat', 'High', 8000),
    ('SUP004', 'Maharastra Traders', 'Maharashtra', 'Medium', 4000),
    ('SUP005', 'MP Grains', 'Madhya Pradesh', 'Medium', 6000),
    ('SUP006', 'UP Sugar Mills', 'Uttar Pradesh', 'Medium', 10000),
    ('SUP007', 'Southern Dairies', 'Tamil Nadu', 'Medium', 2000),
    ('SUP008', 'Eastern Pulses', 'West Bengal', 'Low', 2500),
    ('SUP009', 'Rajasthan Salts', 'Rajasthan', 'Low', 7000),
    ('SUP010', 'Local Mandi', 'Delhi', 'Low', 1500)
]
suppliers_df = pd.DataFrame(supplier_data, columns=['supplier_id', 'name', 'location', 'reliability_tier', 'capacity'])
suppliers_df.to_csv(os.path.join(OUTPUT_DIR, 'suppliers.csv'), index=False)

plants_df = pd.DataFrame([
    ('PLT001', 'Delhi Main Plant', 'Delhi'),
    ('PLT002', 'Mumbai Hub', 'Mumbai'),
    ('PLT003', 'Bangalore Facility', 'Bangalore'),
    ('PLT004', 'Chennai Processing', 'Chennai'),
    ('PLT005', 'Kolkata Depot', 'Kolkata')
], columns=['plant_id', 'name', 'location'])
plants_df.to_csv(os.path.join(OUTPUT_DIR, 'plants.csv'), index=False)

# Supplier-SKU Mapping (each supplier supplies 4-8 random SKUs)
mappings = []
for sup_id in suppliers_df['supplier_id']:
    num_skus = np.random.randint(4, 9)
    assigned_skus = np.random.choice(skus_df['sku_id'], size=num_skus, replace=False)
    for sku in assigned_skus:
        mappings.append((sup_id, sku))
mapping_df = pd.DataFrame(mappings, columns=['supplier_id', 'sku_id'])
mapping_df.to_csv(os.path.join(OUTPUT_DIR, 'supplier_sku_mapping.csv'), index=False)

# 2. Daily Demand Generation (Base + Trend + Seasonality + DayOfWeek + Noise)
demand_records = []
for date in date_range:
    day_of_year = date.dayofyear
    seasonality = np.sin(2 * np.pi * day_of_year / 365)
    day_of_week = date.weekday()
    
    for plant in plants_df['plant_id']:
        for _, sku in skus_df.iterrows():
            base_demand = np.random.uniform(50, 200)
            noise = np.random.normal(0, 10)
            dow_effect = 20 if day_of_week < 5 else -30 # Higher on weekdays
            spike = 300 if np.random.random() < 0.02 else 0 # Random spikes
            
            demand = base_demand + (seasonality * 20) + dow_effect + spike + noise
            demand = max(0, int(demand))
            demand_records.append((date, plant, sku['sku_id'], demand))

demand_df = pd.DataFrame(demand_records, columns=['date', 'plant_id', 'sku_id', 'demand_quantity'])
demand_df.to_csv(os.path.join(OUTPUT_DIR, 'daily_demand.csv'), index=False)

# 3. Price History (Base + Random Walk + Seasonality + Supplier Premium)
price_records = []
sku_prices = {row['sku_id']: row['base_price'] for _, row in skus_df.iterrows()}
current_prices = {sku: sku_prices[sku] for sku in sku_prices}

for date in date_range:
    for sku, base in sku_prices.items():
        current_prices[sku] += np.random.normal(0, base * 0.01) # Random walk
        current_prices[sku] = max(base * 0.5, current_prices[sku]) # Floor
        
    for _, mapping in mapping_df.iterrows():
        sup_id = mapping['supplier_id']
        sku_id = mapping['sku_id']
        tier = suppliers_df.loc[suppliers_df['supplier_id'] == sup_id, 'reliability_tier'].values[0]
        
        premium = 1.05 if tier == 'High' else (1.0 if tier == 'Medium' else 0.95)
        final_price = round(current_prices[sku_id] * premium, 2)
        price_records.append((date, sku_id, sup_id, final_price))

price_df = pd.DataFrame(price_records, columns=['date', 'sku_id', 'supplier_id', 'price'])
price_df.to_csv(os.path.join(OUTPUT_DIR, 'price_history.csv'), index=False)

# 4. Purchase Orders & Performance
# Simulating POs every few days per plant/SKU
po_records = []
delivery_records = []
quality_records = []
po_counter = 1

supplier_stats = {
    'High': {'on_time': 0.95, 'mean_delay': 1, 'rej_rate': (0.01, 0.02), 'lead_time': (2, 4)},
    'Medium': {'on_time': 0.85, 'mean_delay': 3, 'rej_rate': (0.03, 0.05), 'lead_time': (4, 6)},
    'Low': {'on_time': 0.70, 'mean_delay': 6, 'rej_rate': (0.06, 0.08), 'lead_time': (5, 8)}
}

# Subsample dates to generate POs (e.g., every 7 days)
po_dates = date_range[::7]

for date in po_dates:
    for plant in plants_df['plant_id']:
        for sku in skus_df['sku_id']:
            if np.random.random() > 0.5: # 50% chance to order
                possible_suppliers = mapping_df[mapping_df['sku_id'] == sku]['supplier_id'].values
                if len(possible_suppliers) == 0: continue
                sup = np.random.choice(possible_suppliers)
                
                tier = suppliers_df.loc[suppliers_df['supplier_id'] == sup, 'reliability_tier'].values[0]
                stats = supplier_stats[tier]
                
                qty = int(np.random.uniform(500, 2000))
                price = price_df[(price_df['date'] == date) & (price_df['sku_id'] == sku) & (price_df['supplier_id'] == sup)]['price'].values
                price = price[0] if len(price) > 0 else sku_prices[sku]
                
                lead_time = int(np.random.uniform(stats['lead_time'][0], stats['lead_time'][1]))
                exp_delivery = date + timedelta(days=lead_time)
                
                po_id = f"PO{str(po_counter).zfill(6)}"
                po_records.append((po_id, date, sku, sup, plant, qty, price, round(qty * price, 2), exp_delivery))
                
                # Delivery Performance
                if np.random.random() <= stats['on_time']:
                    delay = 0
                else:
                    delay = int(np.random.exponential(stats['mean_delay'])) + 1
                    
                actual_delivery = exp_delivery + timedelta(days=delay)
                actual_lead_time = (actual_delivery - date).days
                on_time = 1 if delay == 0 else 0
                delivery_records.append((po_id, actual_delivery, actual_lead_time, delay, on_time))
                
                # Quality Inspection
                rej_rate = np.random.uniform(stats['rej_rate'][0], stats['rej_rate'][1])
                rej_qty = round(qty * rej_rate, 2)
                quality_records.append((po_id, actual_delivery, qty, rej_qty, round(rej_rate, 4)))
                
                po_counter += 1

po_df = pd.DataFrame(po_records, columns=['po_id', 'date', 'sku_id', 'supplier_id', 'plant_id', 'quantity', 'price_per_unit', 'total_amount', 'expected_delivery_date'])
po_df.to_csv(os.path.join(OUTPUT_DIR, 'purchase_orders.csv'), index=False)

del_df = pd.DataFrame(delivery_records, columns=['po_id', 'actual_delivery_date', 'lead_time_days', 'delay_days', 'on_time_flag'])
del_df.to_csv(os.path.join(OUTPUT_DIR, 'delivery_performance.csv'), index=False)

qual_df = pd.DataFrame(quality_records, columns=['po_id', 'inspection_date', 'total_quantity', 'rejected_quantity', 'rejection_rate'])
qual_df.to_csv(os.path.join(OUTPUT_DIR, 'quality_inspections.csv'), index=False)

# 5. Inventory Snapshots (Simulated random walk anchored by demand/POs)
inv_records = []
for plant in plants_df['plant_id']:
    for sku in skus_df['sku_id']:
        inv = 5000
        for date in date_range:
            inv = max(0, inv + np.random.normal(0, 50)) # Simplistic inventory simulation
            wastage = max(0, np.random.normal(5, 2)) if np.random.random() < 0.1 else 0
            inv_records.append((date, plant, sku, round(inv, 2), round(wastage, 2)))

inv_df = pd.DataFrame(inv_records, columns=['date', 'plant_id', 'sku_id', 'closing_balance', 'wastage_quantity'])
inv_df.to_csv(os.path.join(OUTPUT_DIR, 'inventory_snapshots.csv'), index=False)

print("Synthetic data generation complete. CSVs saved to:", OUTPUT_DIR)
