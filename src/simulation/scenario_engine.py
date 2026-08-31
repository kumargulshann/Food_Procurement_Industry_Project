import datetime
import numpy as np
from typing import Dict, List, Tuple
from .monte_carlo import MonteCarloSimulator, SimulationResult

class ScenarioEngine:
    """
    Generates and evaluates procurement scenarios.
    """
    def __init__(self, simulator: MonteCarloSimulator = None):
        self.simulator = simulator or MonteCarloSimulator()
        
    def generate_candidates(self, sku_id: str, total_quantity: float, available_suppliers: List[Dict], current_inventory: float, horizon_days: int) -> List[Dict]:
        """
        Generate candidates for evaluation.
        """
        candidates = []
        today = datetime.date.today()
        
        sorted_suppliers = sorted(available_suppliers, key=lambda x: x.get('reliability', 0), reverse=True)
        top_suppliers = sorted_suppliers[:4]
        
        if not top_suppliers:
            return candidates
            
        delays = [0, 1, 2]
        
        order_multipliers = [1.0, 1.05, 1.10, 1.20]

        for delay in delays:
            order_date = today + datetime.timedelta(days=delay)
            for multiplier in order_multipliers:
                order_quantity = total_quantity * multiplier
                # Single-supplier candidates
                for supplier in top_suppliers:
                    candidates.append({
                        'allocations': [{'supplier_id': supplier['supplier_id'], 'quantity': order_quantity}],
                        'target_quantity': total_quantity,
                        'safety_stock_pct': multiplier - 1.0,
                        'order_date': order_date,
                        'required_by': today + datetime.timedelta(days=horizon_days)
                    })
                    
                # Split candidates (pairs)
                for i in range(len(top_suppliers)):
                    for j in range(i + 1, len(top_suppliers)):
                        s1 = top_suppliers[i]['supplier_id']
                        s2 = top_suppliers[j]['supplier_id']
                        for split in [(0.7, 0.3), (0.6, 0.4), (0.5, 0.5)]:
                            candidates.append({
                                'allocations': [
                                    {'supplier_id': s1, 'quantity': order_quantity * split[0]},
                                    {'supplier_id': s2, 'quantity': order_quantity * split[1]}
                                ],
                                'target_quantity': total_quantity,
                                'safety_stock_pct': multiplier - 1.0,
                                'order_date': order_date,
                                'required_by': today + datetime.timedelta(days=horizon_days)
                            })
                        
        return candidates
        
    def evaluate_all(self, candidates: List[Dict], models_dict: Dict, sku_info: Dict) -> List[Tuple[Dict, SimulationResult]]:
        """
        Evaluate all candidates using Monte Carlo simulation.
        """
        results = []
        for candidate in candidates:
            self.simulator.rng = np.random.default_rng(seed=self.simulator.random_seed)
            res = self.simulator.simulate_scenario(candidate, models_dict, sku_info)
            results.append((candidate, res))
        return results
