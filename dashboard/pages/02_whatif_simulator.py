import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st
from dashboard.utils import get_or_create_recommender, get_or_run_default_simulation
from dashboard.components.charts import (
    create_cost_distribution_chart, 
    create_scenario_comparison_chart, 
    create_supplier_allocation_chart
)

def format_pct(value):
    pct = value * 100
    if pct == 0:
        return "0.0%"
    if pct < 0.1:
        return "<0.1%"
    return f"{pct:.1f}%"

st.title("🎛️ What-If Simulator")
st.markdown("Configure procurement scenarios, set multi-criteria objective weights, and simulate outcomes with Monte Carlo optimization.")

recommender = get_or_create_recommender()

with st.sidebar:
    st.header("Simulation Parameters")
    options = recommender.get_available_options()
    skus = options.get('skus') or ["SKU001", "SKU002", "SKU003"]
    plants = options.get('plants') or ["PLT001"]
    
    sku_id = st.selectbox("SKU", skus, index=0)
    plant_id = st.selectbox("Plant", plants, index=0)
    req_qty = st.number_input("Required Quantity (units)", value=10000, step=500, min_value=100)
    curr_inv = st.number_input("Current Inventory (units)", value=4000, step=500, min_value=0)
    horizon = st.slider("Procurement Horizon (Days)", 1, 30, 7)
    
    st.subheader("⚖️ Objective Weights")
    w_cost = st.slider("Cost Weight", 0.0, 1.0, 0.40, step=0.05)
    w_stock = st.slider("Stockout Risk Weight", 0.0, 1.0, 0.25, step=0.05)
    w_waste = st.slider("Wastage Weight", 0.0, 1.0, 0.20, step=0.05)
    w_risk = st.slider("Supplier Risk Weight", 0.0, 1.0, 0.15, step=0.05)
    
    # Normalize weights
    total_w = w_cost + w_stock + w_waste + w_risk
    if total_w > 0:
        weights = {
            'cost': w_cost / total_w, 
            'stockout': w_stock / total_w, 
            'wastage': w_waste / total_w, 
            'supply_risk': w_risk / total_w
        }
    else:
        weights = {'cost': 0.25, 'stockout': 0.25, 'wastage': 0.25, 'supply_risk': 0.25}

    run_sim = st.button("🚀 Run Simulation", type="primary", use_container_width=True)

current_signature = {
    'sku_id': sku_id,
    'plant_id': plant_id,
    'required_quantity': req_qty,
    'current_inventory': curr_inv,
    'horizon_days': horizon,
    'weights': weights,
}

should_run = (
    run_sim
    or 'last_result' not in st.session_state
    or st.session_state.get('last_signature') != current_signature
)

if should_run:
    with st.spinner(f"Running Monte Carlo simulations for {sku_id} at {plant_id}..."):
        try:
            result = recommender.recommend(
                sku_id=sku_id, 
                required_quantity=req_qty, 
                current_inventory=curr_inv, 
                horizon_days=horizon, 
                weights=weights, 
                plant_id=plant_id
            )
            st.session_state['last_result'] = result
            st.session_state['last_sku_id'] = sku_id
            st.session_state['last_plant_id'] = plant_id
            st.session_state['last_weights'] = weights
            st.session_state['last_signature'] = current_signature
        except Exception as e:
            st.error(f"Simulation failed: {e}")
            result = None

if 'last_result' in st.session_state and st.session_state['last_result'] is not None:
    res = st.session_state['last_result']
    curr_sku = st.session_state.get('last_sku_id', sku_id)
    curr_plt = st.session_state.get('last_plant_id', plant_id)
    
    st.header(f"💡 AI Recommendation for {curr_sku} ({curr_plt})")
    st.info(f"**Decision Rationale:** {res.explanation}")
    if st.session_state.get('last_weights'):
        active_weights = st.session_state['last_weights']
        st.caption(
            "Active weights used: "
            f"Cost {active_weights['cost']:.2f}, "
            f"Stockout {active_weights['stockout']:.2f}, "
            f"Wastage {active_weights['wastage']:.2f}, "
            f"Supplier risk {active_weights['supply_risk']:.2f}"
        )
    st.markdown(
        f"**Recommended timing:** Order on `{res.recommended_action['order_date']}` "
        f"for requirement date `{res.recommended_action['required_by']}`"
    )
    
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Expected Cost", f"₹{res.expected_cost:,.2f}")
    c2.metric("Stockout Risk", format_pct(res.stockout_probability))
    c3.metric("Expected Wastage", format_pct(res.expected_wastage_pct))
    c4.metric("Supplier Risk Score", f"{res.supply_risk:.2f}")

    details = res.all_scenarios[0][2].details if res.all_scenarios else {}
    with st.expander("Reliability diagnostics"):
        st.markdown(f"- **Demand stockout probability:** {format_pct(details.get('demand_stockout_probability', 0))}")
        st.markdown(f"- **Procurement shortfall probability:** {format_pct(details.get('procurement_shortfall_probability', 0))}")
        st.markdown(f"- **Expected shortfall:** {details.get('expected_shortfall_kg', 0):,.1f} units")
        st.markdown(f"- **Mean demand during horizon:** {details.get('mean_demand', 0):,.1f} units")
        st.markdown(f"- **Mean quantity available by required date:** {details.get('mean_available_by_horizon', 0):,.1f} units")
        st.markdown(f"- **Wastage probability before shelf-life expiry:** {format_pct(details.get('wastage_probability', 0))}")
    
    col_chart1, col_chart2 = st.columns(2)
    with col_chart1:
        if 'allocations' in res.recommended_action:
            st.plotly_chart(create_supplier_allocation_chart(res.recommended_action['allocations']), use_container_width=True)
    with col_chart2:
        if res.all_scenarios and len(res.all_scenarios) > 0:
            top_res = res.all_scenarios[0][2]
            st.plotly_chart(create_cost_distribution_chart(top_res.cost_distribution), use_container_width=True)

    st.subheader("📋 Alternative Candidate Strategies")
    if res.alternatives:
        for i, alt in enumerate(res.alternatives):
            with st.expander(f"Alternative #{i+1} — Score: {alt['score']:.3f} | Expected Cost: ₹{alt['expected_cost']:,.2f}"):
                decision = alt['decision']
                alloc_str = " + ".join([f"{a['quantity']:,.0f} units from **{a['supplier_id']}**" for a in alt['decision']['allocations']])
                st.markdown(f"- **Allocation:** {alloc_str}")
                st.markdown(f"- **Order Date:** {decision['order_date']}")
                st.markdown(f"- **Required By:** {decision['required_by']}")
                st.markdown(f"- **Expected Total Cost:** ₹{alt['expected_cost']:,.2f}")
                st.markdown(f"- **Stockout Risk:** {format_pct(alt['stockout_probability'])}")
                st.markdown(f"- **Expected Wastage:** {format_pct(alt['expected_wastage_pct'])}")
                st.markdown(f"- **Service Level:** {format_pct(alt['service_level'])}")
                st.markdown(f"- **Supplier Risk Score:** {alt['supply_risk']:.2f}")
    else:
        st.write("No viable alternative scenarios found.")
else:
    st.warning("No simulation results available. Click **Run Simulation** to generate recommendations.")
