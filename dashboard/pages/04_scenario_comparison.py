import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st
import pandas as pd
from dashboard.utils import get_or_create_recommender, get_or_run_default_simulation
from dashboard.components.charts import (
    create_radar_chart, 
    create_scenario_comparison_chart, 
    create_cost_distribution_chart
)

def format_pct(value):
    pct = value * 100
    if pct == 0:
        return "0.0%"
    if pct < 0.1:
        return "<0.1%"
    return f"{pct:.1f}%"

st.title("⚖️ Scenario Comparison")
st.markdown("Compare candidate allocation strategies across multiple trade-off dimensions: Cost, Stockout Risk, Wastage, Service Level, and Supply Reliability.")

recommender = get_or_create_recommender()
res = get_or_run_default_simulation(recommender)

if res is None or not res.all_scenarios:
    st.warning("No simulation results available. Please run a scenario in the **What-If Simulator** page first.")
    st.stop()

all_scenarios = res.all_scenarios

if len(all_scenarios) < 2:
    st.warning("Only 1 scenario was evaluated for this SKU/Plant configuration. Try simulating an SKU with multiple suppliers to compare.")
    st.stop()

curr_sku = st.session_state.get('last_sku_id', 'SKU001')
curr_plt = st.session_state.get('last_plant_id', 'PLT001')
st.caption(f"Currently comparing scenarios for SKU **{curr_sku}** at Plant **{curr_plt}**.")

st.subheader("🎯 Select Scenarios to Compare")

# Build scenario labels
scenario_labels = []
for i, (decision, score, sim_res) in enumerate(all_scenarios[:8]):
    alloc_str = " + ".join([f"{a['quantity']:,.0f} from {a['supplier_id']}" for a in decision.get('allocations', [])])
    label = f"Scenario {i+1}: {alloc_str}, safety {decision.get('safety_stock_pct', 0) * 100:.0f}% (Score: {score:.3f})"
    scenario_labels.append(label)

selected_indices = st.multiselect(
    "Choose 2 to 4 scenarios for side-by-side comparison:",
    options=list(range(len(scenario_labels))),
    default=[0, 1] if len(scenario_labels) >= 2 else [0],
    format_func=lambda x: scenario_labels[x],
    max_selections=4
)

if len(selected_indices) < 2:
    st.info("ℹ️ Please select at least 2 scenarios above to generate comparison charts.")
    st.stop()

# Build comparison data
selected = [all_scenarios[i] for i in selected_indices]

st.subheader("📊 Metric Comparison Table")
comparison_data = []
for i, (decision, score, sim_res) in enumerate(selected):
    alloc_str = " + ".join([f"{a['quantity']:,.0f} from {a['supplier_id']}" for a in decision.get('allocations', [])])
    comparison_data.append({
        'Scenario': f"Scenario {selected_indices[i]+1}",
        'Allocation Strategy': alloc_str,
        'Order Date': str(decision.get('order_date')),
        'Required By': str(decision.get('required_by')),
        'Safety Stock': f"{decision.get('safety_stock_pct', 0) * 100:.0f}%",
        'Expected Cost': f"₹{sim_res.expected_cost:,.2f}",
        'Stockout Risk': format_pct(sim_res.stockout_probability),
        'Expected Wastage': format_pct(sim_res.expected_wastage_pct),
        'Service Level': format_pct(sim_res.service_level),
        'Supply Risk Score': f"{sim_res.supply_risk_score:.2f}",
        'Optimization Score': f"{score:.3f}"
    })

df_compare = pd.DataFrame(comparison_data)
st.dataframe(df_compare, use_container_width=True, hide_index=True)

# Visual comparison
st.subheader("📈 Multi-Dimensional Visual Comparison")

col1, col2 = st.columns(2)

with col1:
    # Bar chart comparison
    try:
        scenario_dicts = []
        for decision, score, sim_res in selected:
            scenario_dicts.append({
                'expected_cost': sim_res.expected_cost,
                'stockout_probability': sim_res.stockout_probability,
                'expected_wastage_pct': sim_res.expected_wastage_pct
            })
        fig = create_scenario_comparison_chart(scenario_dicts)
        st.plotly_chart(fig, use_container_width=True)
    except Exception as e:
        st.error(f"Could not create comparison chart: {e}")

with col2:
    # Radar chart
    try:
        metrics_dict = {}
        max_cost = max([s[2].expected_cost for s in all_scenarios[:8]] or [1.0])
        for idx, (decision, score, sim_res) in enumerate(selected):
            label = f"Scenario {selected_indices[idx]+1}"
            # Normalize to 0-1 scale for radar
            cost_efficiency = 1.0 - (sim_res.expected_cost / max_cost) if max_cost > 0 else 1.0
            metrics_dict[label] = {
                'Cost Efficiency': max(0.0, min(cost_efficiency, 1.0)),
                'Stockout Safety': max(0.0, min(1.0 - sim_res.stockout_probability, 1.0)),
                'Low Wastage': max(0.0, min(1.0 - sim_res.expected_wastage_pct, 1.0)),
                'Service Level': max(0.0, min(sim_res.service_level, 1.0)),
                'Supply Reliability': max(0.0, min(1.0 - (sim_res.supply_risk_score / 100.0), 1.0))
            }
        fig_radar = create_radar_chart(metrics_dict)
        st.plotly_chart(fig_radar, use_container_width=True)
    except Exception as e:
        st.error(f"Could not create radar chart: {e}")

# Cost distribution overlay
st.subheader("🎲 Monte Carlo Cost Distribution Overlay")
try:
    import plotly.graph_objects as go
    fig_dist = go.Figure()
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728']
    for idx, (decision, score, sim_res) in enumerate(selected):
        fig_dist.add_trace(go.Histogram(
            x=sim_res.cost_distribution,
            name=f"Scenario {selected_indices[idx]+1}",
            opacity=0.6,
            marker_color=colors[idx % len(colors)],
            nbinsx=40
        ))
    fig_dist.update_layout(
        title="Simulated Cost Outcome Distributions",
        xaxis_title="Total Procurement Cost (INR)",
        yaxis_title="Simulation Frequency",
        barmode='overlay'
    )
    st.plotly_chart(fig_dist, use_container_width=True)
except Exception as e:
    st.error(f"Could not create distribution overlay: {e}")

st.markdown("---")
st.caption("Scenarios are ranked by weighted multi-criteria score. A higher score represents the best balance across cost, risk, stockout safety, and shelf-life wastage.")
