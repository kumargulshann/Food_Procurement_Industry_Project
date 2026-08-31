import os
import sys
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns

# Fix Windows console encoding
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

RAW_DIR = r"e:\VF_Intern\data\raw"
PLOT_DIR = r"e:\VF_Intern\data\eda_plots"
os.makedirs(PLOT_DIR, exist_ok=True)

print("Loading data...")
skus = pd.read_csv(os.path.join(RAW_DIR, 'skus.csv'))
suppliers = pd.read_csv(os.path.join(RAW_DIR, 'suppliers.csv'))
plants = pd.read_csv(os.path.join(RAW_DIR, 'plants.csv'))
demand = pd.read_csv(os.path.join(RAW_DIR, 'daily_demand.csv'), parse_dates=['date'])
prices = pd.read_csv(os.path.join(RAW_DIR, 'price_history.csv'), parse_dates=['date'])
pos = pd.read_csv(os.path.join(RAW_DIR, 'purchase_orders.csv'), parse_dates=['date', 'expected_delivery_date'])
deliveries = pd.read_csv(os.path.join(RAW_DIR, 'delivery_performance.csv'), parse_dates=['actual_delivery_date'])
quality = pd.read_csv(os.path.join(RAW_DIR, 'quality_inspections.csv'), parse_dates=['inspection_date'])

print("Data loaded successfully. Starting EDA...")

# 1. Summary Statistics
print("\n--- Summary Statistics ---")
print(f"Total SKUs: {len(skus)}")
print(f"Total Suppliers: {len(suppliers)}")
print(f"Total Plants: {len(plants)}")
print(f"Total Purchase Orders: {len(pos)}")
print(f"Total Spend: INR {pos['total_amount'].sum():,.2f}")
print(f"Average Supplier On-time Delivery Rate: {deliveries['on_time_flag'].mean():.1%}")
print(f"Average Quality Rejection Rate: {quality['rejection_rate'].mean():.2%}")

# 2. Demand Distribution
plt.figure(figsize=(10, 6))
sns.histplot(demand['demand_quantity'], bins=50, kde=True)
plt.title('Distribution of Daily Demand Quantities')
plt.xlabel('Demand Quantity')
plt.ylabel('Frequency')
plt.savefig(os.path.join(PLOT_DIR, 'demand_distribution.png'))
plt.close()

# 3. Time Series Plot - Overall Demand Trend
monthly_demand = demand.set_index('date').resample('M')['demand_quantity'].sum().reset_index()
plt.figure(figsize=(12, 6))
sns.lineplot(data=monthly_demand, x='date', y='demand_quantity')
plt.title('Monthly Aggregated Demand Trend (2024-2025)')
plt.xlabel('Date')
plt.ylabel('Total Demand')
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(os.path.join(PLOT_DIR, 'monthly_demand_trend.png'))
plt.close()

# 4. Supplier Performance Comparison
supplier_perf = pos.merge(deliveries, on='po_id').merge(suppliers, on='supplier_id')
perf_summary = supplier_perf.groupby(['supplier_id', 'reliability_tier'])[['on_time_flag', 'delay_days']].mean().reset_index()

plt.figure(figsize=(10, 6))
sns.barplot(data=perf_summary, x='supplier_id', y='on_time_flag', hue='reliability_tier', dodge=False)
plt.title('On-time Delivery Rate by Supplier')
plt.ylabel('On-time %')
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(os.path.join(PLOT_DIR, 'supplier_ontime_perf.png'))
plt.close()

# 5. Price Trends
plt.figure(figsize=(12, 6))
sample_skus = ['SKU001', 'SKU010', 'SKU019']
price_sample = prices[prices['sku_id'].isin(sample_skus)]
sns.lineplot(data=price_sample, x='date', y='price', hue='sku_id')
plt.title('Price Trends for Sample SKUs')
plt.xlabel('Date')
plt.ylabel('Price (INR)')
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(os.path.join(PLOT_DIR, 'price_trends_sample.png'))
plt.close()

# 6. Quality Rejection Rates by Supplier Tier
qual_perf = pos.merge(quality, on='po_id').merge(suppliers, on='supplier_id')
plt.figure(figsize=(8, 6))
sns.boxplot(data=qual_perf, x='reliability_tier', y='rejection_rate', order=['High', 'Medium', 'Low'])
plt.title('Quality Rejection Rates by Supplier Reliability Tier')
plt.ylabel('Rejection Rate')
plt.tight_layout()
plt.savefig(os.path.join(PLOT_DIR, 'rejection_rate_by_tier.png'))
plt.close()

print(f"\nEDA completed. Plots saved to: {PLOT_DIR}")

