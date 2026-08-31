import numpy as np
import pandas as pd
import datetime
from dataclasses import dataclass
from typing import Dict, List, Any

@dataclass
class SimulationResult:
    expected_cost: float
    cost_std: float
    stockout_probability: float
    expected_wastage_pct: float
    expected_wastage_kg: float
    service_level: float
    supply_risk_score: float
    cost_distribution: np.ndarray
    details: Dict[str, Any]

class MonteCarloSimulator:
    """
    Monte Carlo Simulator for procurement decisions.
    """
    def __init__(self, n_simulations: int = 5000, random_seed: int = 42):
        self.n_simulations = n_simulations
        self.random_seed = random_seed
        self.rng = np.random.default_rng(seed=random_seed)

    def simulate_scenario(self, decision: Dict, models_dict: Dict, sku_info: Dict) -> SimulationResult:
        """
        Run Monte Carlo simulation for a specific procurement decision.
        """
        sku_id = sku_info.get('sku_id', 'SKU001')
        horizon_days = sku_info.get('horizon_days', 7)
        current_inventory = sku_info.get('current_inventory', 0)
        daily_demand_rate = sku_info.get('daily_demand_rate', 100)
        
        demand_pred = models_dict['demand'].predict(sku_id, sku_info.get('plant_id', 'P1'), horizon_days)
        point_demand = np.asarray(demand_pred['point_forecast'], dtype=float)
        lower_demand = np.asarray(demand_pred['lower_bound'], dtype=float)
        upper_demand = np.asarray(demand_pred['upper_bound'], dtype=float)
        daily_demand_std = np.maximum((upper_demand - lower_demand) / 3.29, point_demand * 0.10)
        daily_demand = self.rng.normal(
            loc=point_demand,
            scale=daily_demand_std,
            size=(self.n_simulations, horizon_days),
        )
        daily_demand = np.maximum(daily_demand, 0)
        simulated_demand = daily_demand.sum(axis=1)
        mean_demand = point_demand.sum()
        
        total_accepted = np.zeros(self.n_simulations)
        total_available_by_horizon = np.zeros(self.n_simulations)
        arrivals_by_day = np.zeros((self.n_simulations, horizon_days))
        total_cost = np.zeros(self.n_simulations)
        weighted_risk = 0.0
        total_ordered_qty = 0
        unit_cost_basis = np.zeros(self.n_simulations)
        
        for alloc in decision['allocations']:
            supplier_id = alloc['supplier_id']
            qty = alloc['quantity']
            total_ordered_qty += qty
            
            risk_pred = models_dict['risk'].predict(supplier_id)
            on_time_prob = risk_pred['on_time_probability']
            lead_time_mean = risk_pred['expected_lead_time']
            lead_time_std = risk_pred['lead_time_std']
            rejection_rate = risk_pred.get('rejection_rate', 0.05)
            risk_score = risk_pred.get('risk_score', 0.5)
            
            weighted_risk += risk_score * qty
            
            price_pred = models_dict['price'].predict(sku_id, supplier_id, horizon_days)
            mean_price = price_pred['point_forecast'].mean()
            std_price = (price_pred['upper_bound'].mean() - price_pred['lower_bound'].mean()) / 4.0
            std_price = max(std_price, 0.01)
            
            simulated_prices = self.rng.normal(loc=mean_price, scale=std_price, size=self.n_simulations)
            simulated_prices = np.maximum(simulated_prices, 0)
            
            simulated_lead_times = self.rng.normal(loc=lead_time_mean, scale=lead_time_std, size=self.n_simulations)
            simulated_lead_times = np.maximum(simulated_lead_times, 0)
            
            days_until_needed = max((decision['required_by'] - decision['order_date']).days, 0)
            is_on_time = self.rng.random(self.n_simulations) < on_time_prob
            late_delay = self.rng.exponential(scale=max(lead_time_std, 0.5), size=self.n_simulations)
            actual_lead_times = simulated_lead_times + np.where(is_on_time, 0, late_delay)
            arrival_days = np.ceil(actual_lead_times).astype(int)
            arrives_by_horizon = arrival_days <= days_until_needed
            
            acceptance_rates = self.rng.normal(loc=1.0 - rejection_rate, scale=0.02, size=self.n_simulations)
            acceptance_rates = np.clip(acceptance_rates, 0, 1)
            accepted_qty = qty * acceptance_rates
            
            total_accepted += accepted_qty
            total_available_by_horizon += np.where(arrives_by_horizon, accepted_qty, 0)
            total_cost += accepted_qty * simulated_prices
            unit_cost_basis += accepted_qty * simulated_prices

            relative_arrival_days = arrival_days + (decision['order_date'] - datetime.date.today()).days
            for day in range(horizon_days):
                arrivals_by_day[:, day] += np.where(relative_arrival_days == day + 1, accepted_qty, 0)
            
        if total_ordered_qty > 0:
            weighted_risk /= total_ordered_qty

        inventory = np.full(self.n_simulations, current_inventory, dtype=float)
        cumulative_stockout_qty = np.zeros(self.n_simulations)
        for day in range(horizon_days):
            inventory += arrivals_by_day[:, day]
            inventory -= daily_demand[:, day]
            day_stockout = np.maximum(-inventory, 0)
            cumulative_stockout_qty += day_stockout
            inventory = np.maximum(inventory, 0)

        required_quantity = sku_info.get('required_quantity', total_ordered_qty)
        procurement_shortfall_qty = np.maximum(required_quantity - total_available_by_horizon, 0)
        demand_stockouts = cumulative_stockout_qty > 0
        procurement_shortfalls = procurement_shortfall_qty > 0
        stockouts = demand_stockouts | procurement_shortfalls
        stockout_qty = cumulative_stockout_qty + procurement_shortfall_qty

        shelf_life_days = sku_info.get('shelf_life_days', 30)
        future_consumption_mean = max(daily_demand_rate, 0) * shelf_life_days
        future_consumption_std = max(daily_demand_rate * 0.25 * np.sqrt(max(shelf_life_days, 1)), 1.0)
        future_consumption = self.rng.normal(
            loc=future_consumption_mean,
            scale=future_consumption_std,
            size=self.n_simulations,
        )
        future_consumption = np.maximum(future_consumption, 0)
        inventory_after_horizon = current_inventory + total_accepted - simulated_demand
        simulated_wastage = np.maximum(inventory_after_horizon - future_consumption, 0)
        wastage_probability = np.mean(simulated_wastage > 0)
        avg_unit_cost = unit_cost_basis / np.maximum(total_accepted, 1)
        wastage_cost = simulated_wastage * avg_unit_cost
        
        stockout_penalty = stockout_qty * sku_info.get('stockout_penalty', 50.0)
        holding_cost = np.maximum(inventory, 0) * sku_info.get('holding_cost_rate', 0.1) * avg_unit_cost
        
        total_cost += stockout_penalty + wastage_cost + holding_cost
        
        expected_cost = np.mean(total_cost)
        cost_std = np.std(total_cost)
        stockout_prob = np.mean(stockouts)
        service_level = 1.0 - stockout_prob
        expected_wastage_kg_sim = np.mean(simulated_wastage)
        expected_wastage_pct_sim = expected_wastage_kg_sim / max(current_inventory + total_ordered_qty, 1)
        
        return SimulationResult(
            expected_cost=float(expected_cost),
            cost_std=float(cost_std),
            stockout_probability=float(stockout_prob),
            expected_wastage_pct=float(expected_wastage_pct_sim),
            expected_wastage_kg=float(expected_wastage_kg_sim),
            service_level=float(service_level),
            supply_risk_score=float(weighted_risk),
            cost_distribution=total_cost,
            details={
                'mean_demand': float(mean_demand),
                'mean_accepted': float(np.mean(total_accepted)),
                'mean_available_by_horizon': float(np.mean(total_available_by_horizon)),
                'demand_stockout_probability': float(np.mean(demand_stockouts)),
                'procurement_shortfall_probability': float(np.mean(procurement_shortfalls)),
                'expected_shortfall_kg': float(np.mean(procurement_shortfall_qty)),
                'expected_ending_inventory': float(np.mean(inventory)),
                'wastage_probability': float(wastage_probability),
                'expected_inventory_after_shelf_life': float(np.mean(inventory_after_horizon - future_consumption)),
            }
        )
