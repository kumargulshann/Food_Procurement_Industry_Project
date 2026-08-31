import pandas as pd
from pathlib import Path
from dataclasses import dataclass
from typing import Dict, List, Any

from src.models.demand_forecast import DemandForecaster
from src.models.supplier_risk import SupplierRiskModel
from src.models.price_forecast import PriceForecaster
from src.models.wastage_model import WastageModel
from src.simulation.scenario_engine import ScenarioEngine
from src.optimization.procurement_optimizer import ProcurementOptimizer
from src.simulation.monte_carlo import SimulationResult

@dataclass
class RecommendationResult:
    recommended_action: Dict
    expected_cost: float
    stockout_probability: float
    expected_wastage_pct: float
    supply_risk: float
    alternatives: List[Dict]
    explanation: str
    all_scenarios: List[Any]

class ProcurementRecommender:
    """
    Main orchestrator for procurement recommendation.
    """
    def __init__(self, data_dir: str = None):
        project_root = Path(__file__).resolve().parents[2]
        self.data_dir = Path(data_dir) if data_dir else project_root / 'data' / 'raw'
        self.models = {}
        self.scenario_engine = ScenarioEngine()
        self.data = {}
        
    def load_and_train_models(self):
        """
        Load data and train all models.
        """
        required_files = {
            'demand': 'daily_demand.csv',
            'delivery': 'delivery_performance.csv',
            'quality': 'quality_inspections.csv',
            'price': 'price_history.csv',
            'inventory': 'inventory_snapshots.csv',
            'skus': 'skus.csv',
            'suppliers': 'suppliers.csv',
            'mapping': 'supplier_sku_mapping.csv',
            'purchase_orders': 'purchase_orders.csv',
            'plants': 'plants.csv',
        }
        missing = [name for name in required_files.values() if not (self.data_dir / name).exists()]
        if missing:
            raise FileNotFoundError(f"Missing data files in {self.data_dir}: {', '.join(missing)}")

        self.data = {
            key: pd.read_csv(self.data_dir / file_name)
            for key, file_name in required_files.items()
        }

        demand_df = self.data['demand']
        delivery_df = self.data['delivery']
        quality_df = self.data['quality']
        price_df = self.data['price']
        inventory_df = self.data['inventory']
        sku_df = self.data['skus']
        po_df = self.data['purchase_orders']
        
        self.models['demand'] = DemandForecaster()
        self.models['demand'].fit(demand_df)
        
        self.models['risk'] = SupplierRiskModel()
        self.models['risk'].fit(delivery_df, quality_df, po_df)
        
        self.models['price'] = PriceForecaster()
        self.models['price'].fit(price_df)
        
        self.models['wastage'] = WastageModel()
        self.models['wastage'].fit(inventory_df, demand_df, sku_df)

    def get_available_options(self) -> Dict[str, List[str]]:
        return {
            'skus': sorted(self.data.get('skus', pd.DataFrame()).get('sku_id', pd.Series(dtype=str)).unique().tolist()),
            'plants': sorted(self.data.get('plants', pd.DataFrame()).get('plant_id', pd.Series(dtype=str)).unique().tolist()),
        }

    def _available_suppliers(self, sku_id: str) -> List[Dict]:
        mapping = self.data.get('mapping', pd.DataFrame())
        suppliers = self.data.get('suppliers', pd.DataFrame())
        risk_model = self.models.get('risk')
        if mapping.empty or suppliers.empty:
            return []

        supplier_ids = mapping.loc[mapping['sku_id'] == sku_id, 'supplier_id'].unique().tolist()
        rows = suppliers[suppliers['supplier_id'].isin(supplier_ids)]
        available = []
        for _, row in rows.iterrows():
            profile = risk_model.predict(row['supplier_id']) if risk_model else {}
            available.append({
                'supplier_id': row['supplier_id'],
                'name': row.get('name', row['supplier_id']),
                'reliability': profile.get('on_time_probability', 0.5),
                'capacity': row.get('capacity', None),
                'risk_score': profile.get('risk_score', 50.0),
            })
        return available

    def _sku_info(self, sku_id: str, plant_id: str, current_inventory: float, horizon_days: int) -> Dict:
        sku_rows = self.data.get('skus', pd.DataFrame())
        shelf_life = 30
        if not sku_rows.empty and sku_id in set(sku_rows['sku_id']):
            shelf_life = int(sku_rows.loc[sku_rows['sku_id'] == sku_id, 'shelf_life_days'].iloc[0])

        demand = self.data.get('demand', pd.DataFrame())
        daily_demand_rate = 100.0
        if not demand.empty:
            subset = demand[(demand['sku_id'] == sku_id) & (demand['plant_id'] == plant_id)]
            if not subset.empty:
                daily_demand_rate = float(subset.tail(90)['demand_quantity'].mean())

        return {
            'sku_id': sku_id,
            'plant_id': plant_id,
            'current_inventory': current_inventory,
            'horizon_days': horizon_days,
            'stockout_penalty': 50.0,
            'holding_cost_rate': 0.1,
            'shelf_life_days': shelf_life,
            'daily_demand_rate': daily_demand_rate
        }
        
    def recommend(self, sku_id: str, required_quantity: float, current_inventory: float, horizon_days: int, weights: Dict[str, float] = None, plant_id: str = 'PLT001') -> RecommendationResult:
        """
        Recommend best procurement action.
        """
        optimizer = ProcurementOptimizer(weights)
        
        if not self.models:
            self.load_and_train_models()

        available_suppliers = self._available_suppliers(sku_id)
        if not available_suppliers:
            return None

        sku_info = self._sku_info(sku_id, plant_id, current_inventory, horizon_days)
        sku_info['required_quantity'] = required_quantity
        
        candidates = self.scenario_engine.generate_candidates(
            sku_id, required_quantity, available_suppliers, current_inventory, horizon_days
        )
        
        results = self.scenario_engine.evaluate_all(candidates, self.models, sku_info)
        ranked = optimizer.optimize(results)
        
        if not ranked:
            return None
            
        best_decision, best_score, best_res = ranked[0]
        
        alts = []
        alt_decision = None
        alt_res = None
        if len(ranked) > 1:
            alt_decision, alt_score, alt_res = ranked[1]
            for dec, score, res in ranked[1:4]:
                alts.append({
                    'decision': dec,
                    'score': score,
                    'expected_cost': res.expected_cost,
                    'stockout_probability': res.stockout_probability,
                    'expected_wastage_pct': res.expected_wastage_pct,
                    'service_level': res.service_level,
                    'supply_risk': res.supply_risk_score,
                })
                
        explanation = optimizer.generate_explanation(best_decision, alt_decision, (best_res, alt_res) if alt_res else (best_res, best_res))
        
        return RecommendationResult(
            recommended_action=best_decision,
            expected_cost=best_res.expected_cost,
            stockout_probability=best_res.stockout_probability,
            expected_wastage_pct=best_res.expected_wastage_pct,
            supply_risk=best_res.supply_risk_score,
            alternatives=alts,
            explanation=explanation,
            all_scenarios=ranked
        )
