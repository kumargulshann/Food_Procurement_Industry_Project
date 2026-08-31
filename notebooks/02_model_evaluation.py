import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import matplotlib
matplotlib.use('Agg')
import pandas as pd
import numpy as np
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from models.demand_forecast import DemandForecaster
from models.supplier_risk import SupplierRiskModel
from models.price_forecast import PriceForecaster
from models.wastage_model import WastageModel

def main():
    data_dir = r"e:\VF_Intern\data\raw"
    
    print("Loading data...")
    skus = pd.read_csv(os.path.join(data_dir, 'skus.csv'))
    daily_demand = pd.read_csv(os.path.join(data_dir, 'daily_demand.csv'))
    delivery = pd.read_csv(os.path.join(data_dir, 'delivery_performance.csv'))
    quality = pd.read_csv(os.path.join(data_dir, 'quality_inspections.csv'))
    price = pd.read_csv(os.path.join(data_dir, 'price_history.csv'))
    inventory = pd.read_csv(os.path.join(data_dir, 'inventory_snapshots.csv'))
    po = pd.read_csv(os.path.join(data_dir, 'purchase_orders.csv'))
    
    print("Training Demand Forecaster...")
    demand_model = DemandForecaster()
    demand_model.fit(daily_demand)
    
    print("Training Supplier Risk Model...")
    risk_model = SupplierRiskModel()
    risk_model.fit(delivery, quality, po)
    
    print("Training Price Forecaster...")
    price_model = PriceForecaster()
    price_model.fit(price)
    
    print("Training Wastage Model...")
    wastage_model = WastageModel()
    wastage_model.fit(inventory, daily_demand, skus)
    
    print("\n=== EVALUATION RESULTS ===")
    
    print("\nDemand Model Metrics (sample):")
    count = 0
    for key, val in demand_model.models.items():
        if val['type'] == 'lgb_style':
            print(f"SKU {key[0]}, Plant {key[1]}: MAE={val['metrics']['MAE']:.2f}, RMSE={val['metrics']['RMSE']:.2f}")
            count += 1
            if count >= 3: break
            
    if count > 0:
        model_info = [v for v in demand_model.models.values() if v['type'] == 'lgb_style'][0]
        feats = model_info['features']
        imps = model_info['model'].feature_importances_
        print("\nDemand Model Feature Importances (sample):")
        for f, imp in zip(feats, imps):
            print(f"  {f}: {imp:.4f}")
            
    print("\nSupplier Risk Rankings:")
    risk_data = []
    for supp, prof in risk_model.supplier_profiles.items():
        risk_data.append({
            'Supplier': supp,
            'Risk Score': prof['risk_score'],
            'On-Time %': prof['on_time_probability']*100,
            'Reject %': prof['rejection_rate']*100
        })
    risk_df = pd.DataFrame(risk_data).sort_values('Risk Score', ascending=False)
    print(risk_df.to_string(index=False))
    
    print("\nPrice Forecast (sample, horizon 30 days):")
    sample_sku = price['sku_id'].iloc[0]
    sample_supp = price['supplier_id'].iloc[0]
    p_pred = price_model.predict(sample_sku, sample_supp, 30)
    print(f"SKU {sample_sku}, Supp {sample_supp}: Next day price: {p_pred['point_forecast'][0]:.2f}")
    
    print("\nWastage Prediction (sample):")
    w_pred = wastage_model.predict(sample_sku, quantity=1000, shelf_life_remaining_days=10, daily_demand_rate=50)
    print(f"Prob Wastage: {w_pred['wastage_probability']:.2f}")
    print(f"Expected Wastage KG: {w_pred['expected_wastage_kg']:.2f}")

if __name__ == '__main__':
    main()
