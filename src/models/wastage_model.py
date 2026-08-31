import numpy as np
import pandas as pd
from scipy.stats import norm

class WastageModel:
    def __init__(self):
        self.sku_info = {}
        
    def fit(self, inventory_df, demand_df, sku_df):
        self.sku_info = sku_df.set_index('sku_id')['shelf_life_days'].to_dict()
        
    def predict(self, sku_id, quantity, shelf_life_remaining_days, daily_demand_rate):
        if sku_id not in self.sku_info:
            return {'wastage_probability': 0.0, 'expected_wastage_pct': 0.0, 'expected_wastage_kg': 0.0}
            
        if daily_demand_rate <= 0:
            return {'wastage_probability': 1.0, 'expected_wastage_pct': 100.0, 'expected_wastage_kg': float(quantity)}
            
        expected_days_to_consume = quantity / daily_demand_rate
        
        demand_std = daily_demand_rate * 0.2
        demand_over_horizon = daily_demand_rate * shelf_life_remaining_days
        std_over_horizon = demand_std * np.sqrt(shelf_life_remaining_days)
        
        prob_wastage = norm.cdf(quantity, loc=demand_over_horizon, scale=std_over_horizon)
        
        if expected_days_to_consume > shelf_life_remaining_days:
            expected_wastage = quantity - demand_over_horizon
            pct = (expected_wastage / quantity) * 100.0
        else:
            expected_wastage = 0.0
            pct = 0.0
            
        return {
            'wastage_probability': float(prob_wastage),
            'expected_wastage_pct': float(max(0, min(100, pct))),
            'expected_wastage_kg': float(max(0, expected_wastage))
        }
