import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

import os
# Ensure the root project directory is in the python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.recommendation.recommender import ProcurementRecommender

def main():
    print("Initializing Recommender...")
    recommender = ProcurementRecommender()
    
    print("Loading Data & Training Models...")
    recommender.load_and_train_models()
    
    print("Running Recommendation for SKU001...")
    result = recommender.recommend(
        sku_id='SKU001',
        required_quantity=10000,
        current_inventory=4000,
        horizon_days=7
    )
    
    print("\n" + "="*50)
    print("RECOMMENDATION SUMMARY")
    print("="*50)
    print(f"Explanation: {result.explanation}")
    print(f"Expected Cost: {result.expected_cost:.2f} INR")
    print(f"Stockout Probability: {result.stockout_probability:.2%}")
    print(f"Supply Risk Score: {result.supply_risk:.4f}")
    print(f"Expected Wastage %: {result.expected_wastage_pct:.2%}")
    
    print("\n" + "-"*50)
    print("RECOMMENDED ACTION")
    print("-"*50)
    for k, v in result.recommended_action.items():
        print(f"{k}: {v}")
        
    print("\n" + "-"*50)
    print("ALTERNATIVES")
    print("-"*50)
    for i, alt in enumerate(result.alternatives, 1):
        print(f"\nAlternative {i} (Score: {alt['score']:.4f}):")
        for k, v in alt['decision'].items():
            print(f"  {k}: {v}")
        print(f"  Expected Cost: {alt['expected_cost']:.2f} INR")

if __name__ == "__main__":
    main()
