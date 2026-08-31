import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import numpy as np

def create_metric_card(label, value, delta=None, color="normal"):
    st.metric(label=label, value=value, delta=delta, delta_color=color)

def create_cost_distribution_chart(cost_array):
    fig = px.histogram(x=cost_array, nbins=50, title="Cost Distribution (Monte Carlo)",
                       labels={"x": "Total Cost (INR)", "y": "Frequency"},
                       color_discrete_sequence=['#1f77b4'])
    fig.update_layout(showlegend=False)
    return fig

def create_scenario_comparison_chart(scenarios):
    labels = []
    costs = []
    stockouts = []
    wastages = []
    
    for i, s in enumerate(scenarios):
        res = s['expected_cost'] if isinstance(s, dict) else s[2].expected_cost
        stock = s['stockout_probability'] if isinstance(s, dict) else s[2].stockout_probability
        waste = s['expected_wastage_pct'] if isinstance(s, dict) else s[2].expected_wastage_pct
        labels.append(f"Scenario {i+1}")
        costs.append(res)
        stockouts.append(stock * 100)
        wastages.append(waste * 100)

    fig = go.Figure(data=[
        go.Bar(name='Cost (INR)', x=labels, y=costs, yaxis='y', marker_color='#1f77b4'),
        go.Bar(name='Stockout Risk (%)', x=labels, y=stockouts, yaxis='y2', marker_color='#ff7f0e'),
        go.Bar(name='Wastage (%)', x=labels, y=wastages, yaxis='y2', marker_color='#2ca02c')
    ])

    fig.update_layout(
        title="Scenario Comparison",
        barmode='group',
        yaxis=dict(title='Cost (INR)'),
        yaxis2=dict(title='Percentage (%)', overlaying='y', side='right')
    )
    return fig

def create_supplier_allocation_chart(allocations):
    labels = [a['supplier_id'] for a in allocations]
    values = [a['quantity'] for a in allocations]
    fig = px.pie(values=values, names=labels, title="Supplier Allocation", hole=0.4)
    return fig

def create_radar_chart(metrics_dict):
    if not metrics_dict:
        return go.Figure()
    
    first_val = next(iter(metrics_dict.values()))
    if isinstance(first_val, dict):
        categories = list(first_val.keys())
    else:
        categories = list(metrics_dict.keys())

    fig = go.Figure()

    for name, metrics in metrics_dict.items():
        if isinstance(metrics, dict):
            values = [metrics.get(cat, 0) for cat in categories]
            fig.add_trace(go.Scatterpolar(
                r=values + [values[0]],
                theta=categories + [categories[0]],
                fill='toself',
                name=name
            ))

    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 1])),
        showlegend=True,
        title="Metric Comparison (Normalized)"
    )
    return fig

def create_baseline_comparison_chart(baseline_results, ai_results=None):
    labels = list(baseline_results.keys())
    costs = [v['total_cost'] for v in baseline_results.values()]
    
    fig = px.bar(x=labels, y=costs, title="Total Cost Comparison",
                 labels={'x': 'Policy', 'y': 'Total Cost (INR)'},
                 color=labels)
    return fig
