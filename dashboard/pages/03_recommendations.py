import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st
import pandas as pd
from dashboard.utils import get_or_create_recommender, get_or_run_default_simulation

def format_pct(value):
    pct = value * 100
    if pct == 0:
        return "0.0%"
    if pct < 0.1:
        return "<0.1%"
    return f"{pct:.1f}%"

st.title("💡 Recommendation Details")
st.markdown("In-depth analysis of AI-generated procurement policies, supplier allocation mixes, and expected outcome distributions.")

recommender = get_or_create_recommender()
res = get_or_run_default_simulation(recommender)

if res is None:
    st.warning("No recommendations available. Please visit the **What-If Simulator** page to run a scenario.")
else:
    curr_sku = st.session_state.get('last_sku_id', 'SKU001')
    curr_plt = st.session_state.get('last_plant_id', 'PLT001')
    
    st.info(f"📍 **Target Configuration**: SKU: `{curr_sku}` | Plant: `{curr_plt}`\n\n**Decision Rationale:** {res.explanation}")
    
    st.header("🏆 Top Recommendations Breakdown")
    
    top_scenarios = res.all_scenarios[:3] if res.all_scenarios else []
    
    for i, (decision, score, sim_res) in enumerate(top_scenarios):
        st.subheader(f"Rank #{i+1} — Optimization Score: `{score:.3f}`")
        st.caption(
            f"Order date: `{decision.get('order_date')}` | "
            f"Required by: `{decision.get('required_by')}` | "
            f"Safety stock: `{decision.get('safety_stock_pct', 0) * 100:.0f}%`"
        )
        
        c1, c2 = st.columns([1, 1.2])
        
        with c1:
            st.markdown("##### 📦 Sourcing Allocation")
            allocs = decision.get('allocations', [])
            if allocs:
                df_alloc = pd.DataFrame(allocs)
                rename_map = {'supplier_id': 'Supplier ID', 'quantity': 'Quantity (Units)'}
                df_alloc = df_alloc.rename(columns={k: v for k, v in rename_map.items() if k in df_alloc.columns})
                if 'Quantity (Units)' in df_alloc.columns:
                    df_alloc['Quantity (Units)'] = df_alloc['Quantity (Units)'].map(lambda x: f"{x:,.0f}")
                st.dataframe(df_alloc, use_container_width=True, hide_index=True)
            else:
                st.write("No specific supplier allocation.")
            
        with c2:
            st.markdown("##### 📊 Projected Risk & Cost Metrics")
            df_outcomes = pd.DataFrame({
                "Evaluation Metric": [
                    "Expected Total Cost", 
                    "Cost Standard Deviation", 
                    "Stockout Probability", 
                    "Expected Wastage", 
                    "Service Level", 
                    "Supplier Risk Score"
                ],
                "Value": [
                    f"₹{sim_res.expected_cost:,.2f}",
                    f"₹{sim_res.cost_std:,.2f}",
                    format_pct(sim_res.stockout_probability),
                    format_pct(sim_res.expected_wastage_pct),
                    format_pct(sim_res.service_level),
                    f"{sim_res.supply_risk_score:.2f} / 100"
                ]
            })
            st.dataframe(df_outcomes, use_container_width=True, hide_index=True)

            details = sim_res.details
            st.caption(
                f"Demand stockout: {format_pct(details.get('demand_stockout_probability', 0))} | "
                f"Procurement shortfall: {format_pct(details.get('procurement_shortfall_probability', 0))} | "
                f"Wastage probability: {format_pct(details.get('wastage_probability', 0))}"
            )
        
        st.markdown("---")
