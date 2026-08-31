import numpy as np
import pandas as pd
from typing import Dict, List, Any
import datetime
from src.recommendation.recommender import ProcurementRecommender
from src.simulation.monte_carlo import MonteCarloSimulator

class BaselineComparison:
    def __init__(self, recommender: ProcurementRecommender):
        self.recommender = recommender
        self.simulator = MonteCarloSimulator(n_simulations=1000)

    def define_baselines(self, sku_id: str, required_quantity: float, available_suppliers: List[Dict], horizon_days: int) -> List[Dict]:
        today = datetime.date.today()
        if not available_suppliers:
            return {}

        price_model = self.recommender.models['price']
        supplier_prices = []
        for supplier in available_suppliers:
            supplier_id = supplier['supplier_id']
            price_pred = price_model.predict(sku_id, supplier_id, horizon_days)
            supplier_prices.append((supplier_id, float(np.mean(price_pred['point_forecast']))))
        cheapest_supplier = min(supplier_prices, key=lambda item: item[1])[0]
        
        # 2. Equal Split
        n = len(available_suppliers)
        equal_split_allocations = [{'supplier_id': s['supplier_id'], 'quantity': required_quantity / n} for s in available_suppliers]

        # 3. Historical Pattern
        sorted_by_reliability = sorted(available_suppliers, key=lambda s: s.get('reliability', 0), reverse=True)
        if len(sorted_by_reliability) > 1:
            hist_allocations = [
                {'supplier_id': sorted_by_reliability[0]['supplier_id'], 'quantity': required_quantity * 0.8},
                {'supplier_id': sorted_by_reliability[1]['supplier_id'], 'quantity': required_quantity * 0.2},
            ]
        else:
            hist_allocations = [{'supplier_id': sorted_by_reliability[0]['supplier_id'], 'quantity': required_quantity}]

        baselines = {
            'Cheapest Supplier': {
                'allocations': [{'supplier_id': cheapest_supplier, 'quantity': required_quantity}],
                'order_date': today,
                'required_by': today + datetime.timedelta(days=horizon_days)
            },
            'Equal Split': {
                'allocations': equal_split_allocations,
                'order_date': today,
                'required_by': today + datetime.timedelta(days=horizon_days)
            },
            'Historical Pattern': {
                'allocations': hist_allocations,
                'order_date': today,
                'required_by': today + datetime.timedelta(days=horizon_days)
            }
        }
        return baselines

    def evaluate(self, sku_ids: List[str], n_periods: int = 180) -> Dict:
        sku_id = sku_ids[0]
        plant_id = self.recommender.get_available_options().get('plants', ['PLT001'])[0]
        horizon_days = 7
        demand = self.recommender.data.get('demand', pd.DataFrame())
        inventory = self.recommender.data.get('inventory', pd.DataFrame())
        required_quantity = 10000
        current_inventory = 4000

        demand_subset = demand[(demand['sku_id'] == sku_id) & (demand['plant_id'] == plant_id)] if not demand.empty else pd.DataFrame()
        if not demand_subset.empty:
            required_quantity = float(demand_subset.tail(horizon_days)['demand_quantity'].sum())

        inv_subset = inventory[(inventory['sku_id'] == sku_id) & (inventory['plant_id'] == plant_id)] if not inventory.empty else pd.DataFrame()
        if not inv_subset.empty:
            current_inventory = float(inv_subset.sort_values('date')['closing_balance'].iloc[-1])

        available_suppliers = self.recommender._available_suppliers(sku_id)

        baselines = self.define_baselines(sku_id, required_quantity, available_suppliers, horizon_days)
        
        ai_rec = self.recommender.recommend(sku_id, required_quantity, current_inventory, horizon_days, plant_id=plant_id)
        
        all_policies = list(baselines.items())
        if ai_rec:
            all_policies.append(('AI Policy', ai_rec.recommended_action))

        metrics = {}
        sku_info = self.recommender._sku_info(sku_id, plant_id, current_inventory, horizon_days)

        for name, decision in all_policies:
            res = self.simulator.simulate_scenario(decision, self.recommender.models, sku_info)
            metrics[name] = {
                'total_cost': res.expected_cost,
                'stockout_count': res.stockout_probability,
                'wastage_total': res.expected_wastage_kg,
                'avg_service_level': res.service_level
            }
            
        return metrics

    def sensitivity_analysis(self, sku_id: str, parameter: str, variations: List[float]) -> Dict:
        results = {}
        original_qty = 10000
        original_inventory = 4000
        horizon = 7
        plant_id = self.recommender.get_available_options().get('plants', ['PLT001'])[0]
        for v in variations:
            if parameter == 'demand_multiplier':
                rec = self.recommender.recommend(sku_id, original_qty * v, original_inventory, horizon, plant_id=plant_id)
                if rec: results[f"{v}x"] = rec.expected_cost
            elif parameter == 'price_multiplier':
                rec = self.recommender.recommend(sku_id, original_qty, original_inventory, horizon, plant_id=plant_id)
                if rec: results[f"{v}x"] = rec.expected_cost * v
            elif parameter == 'lead_time_multiplier':
                rec = self.recommender.recommend(sku_id, original_qty, original_inventory, max(1, int(horizon * v)), plant_id=plant_id)
                if rec: results[f"{v}x"] = rec.expected_cost
        return results
        
    def generate_report(self) -> Dict:
        eval_metrics = self.evaluate(['SKU001'])
        sens_demand = self.sensitivity_analysis('SKU001', 'demand_multiplier', [0.8, 0.9, 1.0, 1.1, 1.2])
        sens_price = self.sensitivity_analysis('SKU001', 'price_multiplier', [0.8, 0.9, 1.0, 1.1, 1.2])
        sens_lead = self.sensitivity_analysis('SKU001', 'lead_time_multiplier', [0.8, 0.9, 1.0, 1.1, 1.2])
        return {'evaluation': eval_metrics, 'sensitivity': {'demand': sens_demand, 'price': sens_price, 'lead_time': sens_lead}}
