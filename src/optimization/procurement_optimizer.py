import numpy as np
from typing import Dict, List, Tuple
from src.simulation.monte_carlo import SimulationResult

class ProcurementOptimizer:
    """
    Optimizes and ranks procurement scenarios based on simulated metrics.
    """
    def __init__(self, weights: Dict[str, float] = None):
        if weights is None:
            self.weights = {'cost': 0.40, 'stockout': 0.25, 'wastage': 0.20, 'supply_risk': 0.15}
        else:
            self.weights = weights
            
    def optimize(self, scenario_results: List[Tuple[Dict, SimulationResult]]) -> List[Tuple[Dict, float, SimulationResult]]:
        """
        Rank the scenarios based on a weighted sum of normalized metrics.
        """
        if not scenario_results:
            return []
            
        costs = np.array([res.expected_cost for _, res in scenario_results])
        stockouts = np.array([res.stockout_probability for _, res in scenario_results])
        wastages = np.array([res.expected_wastage_pct for _, res in scenario_results])
        risks = np.array([res.supply_risk_score for _, res in scenario_results])
        
        def normalize(arr):
            min_val = np.min(arr)
            max_val = np.max(arr)
            if max_val > min_val:
                return (arr - min_val) / (max_val - min_val)
            return np.zeros_like(arr)
            
        norm_costs = normalize(costs)
        norm_wastages = normalize(wastages)
        norm_risks = normalize(risks)
        
        cost_scores = 1.0 - norm_costs
        stockout_scores = 1.0 - stockouts
        wastage_scores = 1.0 - norm_wastages
        risk_scores = 1.0 - norm_risks
        
        total_scores = (
            self.weights['cost'] * cost_scores +
            self.weights['stockout'] * stockout_scores +
            self.weights['wastage'] * wastage_scores +
            self.weights['supply_risk'] * risk_scores
        )
        
        ranked_results = []
        for i, (decision, res) in enumerate(scenario_results):
            ranked_results.append((decision, float(total_scores[i]), res))
            
        ranked_results.sort(key=lambda x: x[1], reverse=True)
        return ranked_results
        
    def generate_explanation(self, recommended_decision: Dict, alternative_decision: Dict, results: Tuple[SimulationResult, SimulationResult]) -> str:
        """
        Generate a natural language explanation for the recommendation.
        """
        rec_res, alt_res = results
        allocs = recommended_decision['allocations']
        
        desc = "The recommended split of "
        desc += " + ".join([f"{a['quantity']:.0f} from {a['supplier_id']}" for a in allocs])
        
        desc += f" provides an expected cost of {rec_res.expected_cost:.2f} INR, "
        desc += f"with a stockout probability of {rec_res.stockout_probability:.2%}. "
        
        if alternative_decision:
            desc += "Compared to the alternative, this option offers a better balance across cost, risk, and wastage."
            
        return desc
