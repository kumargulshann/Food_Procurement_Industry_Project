import numpy as np
import pandas as pd
import scipy.stats as stats

class SupplierRiskModel:
    def __init__(self):
        self.supplier_profiles = {}
        
    def fit(self, delivery_df, quality_df, po_df):
        delivery = pd.merge(delivery_df, po_df[['po_id', 'supplier_id']], on='po_id', how='left')
        quality = pd.merge(quality_df, po_df[['po_id', 'supplier_id']], on='po_id', how='left')
        
        for supp_id in delivery['supplier_id'].unique():
            d_supp = delivery[delivery['supplier_id'] == supp_id]
            q_supp = quality[quality['supplier_id'] == supp_id]
            
            on_time_prob = d_supp['on_time_flag'].mean()
            mean_lt = d_supp['lead_time_days'].mean()
            std_lt = d_supp['lead_time_days'].std()
            
            rej_rate = q_supp['rejected_quantity'].sum() / q_supp['total_quantity'].sum() if len(q_supp) > 0 and q_supp['total_quantity'].sum() > 0 else 0.0
            
            if np.isnan(std_lt) or std_lt == 0:
                std_lt = 0.1
                
            if len(d_supp['lead_time_days'].dropna()) > 0:
                shape, loc, scale = stats.gamma.fit(d_supp['lead_time_days'].dropna())
            else:
                shape, loc, scale = 2.0, 0, 7.0
            
            late_penalty = (1 - on_time_prob) * 40 if not pd.isna(on_time_prob) else 40
            rej_penalty = rej_rate * 40
            var_penalty = (std_lt / mean_lt) * 20 if mean_lt > 0 else 0
            risk_score = min(100, max(0, late_penalty + rej_penalty + var_penalty))
            
            self.supplier_profiles[supp_id] = {
                'on_time_probability': on_time_prob if not pd.isna(on_time_prob) else 0.5,
                'expected_lead_time': mean_lt if not pd.isna(mean_lt) else 14.0,
                'lead_time_std': std_lt,
                'rejection_rate': rej_rate,
                'risk_score': risk_score,
                'lead_time_distribution_params': (shape, loc, scale)
            }
            
    def predict(self, supplier_id):
        if supplier_id in self.supplier_profiles:
            return self.supplier_profiles[supplier_id]
        else:
            return {
                'on_time_probability': 0.5,
                'expected_lead_time': 14.0,
                'lead_time_std': 2.0,
                'rejection_rate': 0.05,
                'risk_score': 50.0,
                'lead_time_distribution_params': (2.0, 0, 7.0)
            }
