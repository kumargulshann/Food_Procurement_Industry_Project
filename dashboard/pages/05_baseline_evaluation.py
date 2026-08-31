import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from dashboard.utils import get_or_create_recommender
from dashboard.components.charts import create_baseline_comparison_chart

st.title("📈 Baseline vs AI Policy Evaluation")

recommender = get_or_create_recommender()

st.markdown("""
Compare the **AI-Driven Multi-Objective Policy** against traditional procurement baseline heuristics:
- 🏷️ **Cheapest Supplier**: Always purchase 100% of volume from the lowest unit-cost vendor.
- ➗ **Equal Split**: Distribute allocation equally across all qualified vendors.
- 📜 **Historical Pattern**: Follow the traditional 80/20 heuristic prioritizing historical volume.
""")

run_eval = st.button("🚀 Run Baseline Evaluation & Sensitivity Analysis", type="primary", use_container_width=True)

if run_eval:
    with st.spinner("Running comprehensive baseline simulation and sensitivity tests..."):
        try:
            from src.evaluation.baseline_comparison import BaselineComparison
            bc = BaselineComparison(recommender)
            report = bc.generate_report()
            st.session_state['baseline_report'] = report
        except Exception as e:
            st.error(f"Evaluation failed: {e}")
            import traceback
            st.code(traceback.format_exc())

if 'baseline_report' in st.session_state and st.session_state['baseline_report'] is not None:
    report = st.session_state['baseline_report']
    eval_metrics = report.get('evaluation', {})
    sensitivity = report.get('sensitivity', {})

    # ---- Policy Comparison ----
    st.header("📊 Policy Performance Comparison")

    # Metrics table
    policy_data = []
    for policy_name, metrics in eval_metrics.items():
        policy_data.append({
            'Procurement Policy': policy_name,
            'Total Expected Cost': f"₹{metrics['total_cost']:,.2f}",
            'Stockout Probability': f"{metrics['stockout_count'] * 100:.1f}%",
            'Wastage (kg)': f"{metrics['wastage_total']:,.1f}",
            'Service Level': f"{metrics['avg_service_level'] * 100:.1f}%"
        })
    
    df_policy = pd.DataFrame(policy_data)
    st.dataframe(df_policy, use_container_width=True, hide_index=True)

    # Visualizations
    col1, col2 = st.columns(2)
    
    with col1:
        fig_cost = create_baseline_comparison_chart(eval_metrics)
        st.plotly_chart(fig_cost, use_container_width=True)
    
    with col2:
        policies = list(eval_metrics.keys())
        service_levels = [eval_metrics[p]['avg_service_level'] * 100 for p in policies]
        stockouts = [eval_metrics[p]['stockout_count'] * 100 for p in policies]
        
        fig_service = go.Figure(data=[
            go.Bar(name='Service Level (%)', x=policies, y=service_levels, marker_color='#2ca02c'),
            go.Bar(name='Stockout Risk (%)', x=policies, y=stockouts, marker_color='#d62728')
        ])
        fig_service.update_layout(title="Service Level vs Stockout Risk by Policy", barmode='group')
        st.plotly_chart(fig_service, use_container_width=True)

    # ---- AI vs Best Baseline ----
    st.header("🎯 AI Policy Strategic Impact")
    
    if 'AI Policy' in eval_metrics:
        ai_cost = eval_metrics['AI Policy']['total_cost']
        baseline_costs = {k: v['total_cost'] for k, v in eval_metrics.items() if k != 'AI Policy'}
        
        if baseline_costs:
            cheapest_baseline_name = min(baseline_costs, key=baseline_costs.get)
            cheapest_baseline_cost = baseline_costs[cheapest_baseline_name]
            
            cost_saving = cheapest_baseline_cost - ai_cost
            cost_saving_pct = (cost_saving / cheapest_baseline_cost * 100) if cheapest_baseline_cost > 0 else 0
            
            c1, c2, c3 = st.columns(3)
            c1.metric("AI Policy Cost", f"₹{ai_cost:,.0f}")
            c2.metric(f"vs {cheapest_baseline_name}", f"₹{cost_saving:,.0f}", delta=f"{cost_saving_pct:+.1f}%")
            
            ai_stockout = eval_metrics['AI Policy']['stockout_count'] * 100
            baseline_stockout = eval_metrics[cheapest_baseline_name]['stockout_count'] * 100
            stockout_improvement = baseline_stockout - ai_stockout
            c3.metric("Stockout Risk Improvement", f"{stockout_improvement:+.1f} pp")
    else:
        st.info("AI Policy comparison data unavailable.")

    # ---- Sensitivity Analysis ----
    st.header("🔬 Sensitivity Analysis")
    st.markdown("Assess how AI recommendation costs respond to perturbations in key market factors.")
    
    tab1, tab2, tab3 = st.tabs(["Demand Stress Test", "Price Volatility Test", "Lead Time Delay Test"])
    
    with tab1:
        if sensitivity.get('demand'):
            sens_df = pd.DataFrame(list(sensitivity['demand'].items()), columns=['Multiplier', 'Expected Cost (INR)'])
            fig_sens = px.line(sens_df, x='Multiplier', y='Expected Cost (INR)', 
                             title='Cost Sensitivity to Demand Multiplier',
                             markers=True)
            fig_sens.update_layout(xaxis_title="Demand Multiplier", yaxis_title="Expected Cost (INR)")
            st.plotly_chart(fig_sens, use_container_width=True)
            st.dataframe(sens_df, use_container_width=True, hide_index=True)
        else:
            st.info("No demand sensitivity data available.")
    
    with tab2:
        if sensitivity.get('price'):
            sens_df = pd.DataFrame(list(sensitivity['price'].items()), columns=['Multiplier', 'Expected Cost (INR)'])
            fig_sens = px.line(sens_df, x='Multiplier', y='Expected Cost (INR)',
                             title='Cost Sensitivity to Price Multiplier',
                             markers=True)
            fig_sens.update_layout(xaxis_title="Price Multiplier", yaxis_title="Expected Cost (INR)")
            st.plotly_chart(fig_sens, use_container_width=True)
            st.dataframe(sens_df, use_container_width=True, hide_index=True)
        else:
            st.info("No price sensitivity data available.")
    
    with tab3:
        if sensitivity.get('lead_time'):
            sens_df = pd.DataFrame(list(sensitivity['lead_time'].items()), columns=['Multiplier', 'Expected Cost (INR)'])
            fig_sens = px.line(sens_df, x='Multiplier', y='Expected Cost (INR)',
                             title='Cost Sensitivity to Lead Time Multiplier',
                             markers=True)
            fig_sens.update_layout(xaxis_title="Lead Time Multiplier", yaxis_title="Expected Cost (INR)")
            st.plotly_chart(fig_sens, use_container_width=True)
            st.dataframe(sens_df, use_container_width=True, hide_index=True)
        else:
            st.info("No lead time sensitivity data available.")

    # ---- Limitations ----
    st.header("📌 Assumptions & Operational Bounds")
    st.markdown("""
    - **Stationary Horizon**: Demand and pricing models estimate near-term patterns over the specified simulation horizon.
    - **Probabilistic Risk Estimation**: Supplier lead times and defect ratios are modeled from historical on-time and inspection distributions.
    - **Multi-Objective Trade-Offs**: Optimization minimizes the weighted composite score across expected cost, stockout penalty, shelf-life wastage, and supplier reliability risk.
    """)
else:
    st.info("💡 Click **Run Baseline Evaluation & Sensitivity Analysis** above to evaluate and compare strategies.")
