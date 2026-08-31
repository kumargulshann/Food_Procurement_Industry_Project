# AI-Driven Procurement Decision Intelligence & What-If Simulator

A complete AI-powered procurement decision-support system for the food industry that recommends **what to buy, how much, from whom, and when** — backed by demand forecasting, supplier risk modeling, Monte Carlo simulation, and multi-objective optimization.

## Project Structure

```
VF_Intern/
├── docs/                          # Business & product documents
│   ├── business_understanding.md
│   ├── stakeholder_mapping.md
│   ├── procurement_workflow.md
│   ├── problem_hypotheses.md
│   ├── prd.md
│   ├── kpi_framework.md
│   └── wireframe.md
├── data/
│   ├── raw/                       # Synthetic CSV datasets
│   ├── eda_plots/                 # EDA visualizations
│   ├── data_dictionary.md
│   └── er_diagram.md
├── notebooks/
│   ├── 01_eda.py                  # Exploratory Data Analysis
│   ├── 02_model_evaluation.py     # Model training & evaluation
│   └── 03_test_pipeline.py        # End-to-end pipeline test
├── src/
│   ├── data_generation/
│   │   └── synthetic_data.py      # Synthetic dataset generator
│   ├── models/
│   │   ├── demand_forecast.py     # SKU-level demand forecasting
│   │   ├── supplier_risk.py       # Supplier risk profiling
│   │   ├── price_forecast.py      # Purchase price forecasting
│   │   └── wastage_model.py       # Wastage/expiry prediction
│   ├── simulation/
│   │   ├── monte_carlo.py         # Monte Carlo simulation engine
│   │   └── scenario_engine.py     # Procurement scenario generator
│   ├── optimization/
│   │   └── procurement_optimizer.py  # Multi-objective optimizer
│   ├── recommendation/
│   │   └── recommender.py         # Main recommendation orchestrator
│   └── evaluation/
│       └── baseline_comparison.py # AI vs baseline policy evaluation
├── dashboard/
│   ├── app.py                     # Streamlit entry point
│   ├── pages/
│   │   ├── 01_overview.py
│   │   ├── 02_whatif_simulator.py
│   │   ├── 03_recommendations.py
│   │   ├── 04_scenario_comparison.py
│   │   └── 05_baseline_evaluation.py
│   └── components/
│       └── charts.py              # Reusable Plotly chart functions
└── requirements.txt
```

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Generate Synthetic Data

```bash
python src/data_generation/synthetic_data.py
```

This creates 10 CSV files in `data/raw/` with 2 years of daily procurement data for 20 SKUs, 10 suppliers, and 5 plants.

### 3. Run EDA (Optional)

```bash
python notebooks/01_eda.py
```

Generates exploratory plots in `data/eda_plots/`.

### 4. Evaluate Models (Optional)

```bash
python notebooks/02_model_evaluation.py
```

### 5. Launch Dashboard

```bash
cd dashboard
streamlit run app.py
```

The dashboard will load models on startup and provide an interactive procurement decision interface.

## Dashboard Pages

### Overview
System description, key data metrics, and quick-start guide.

### What-If Simulator
Enter a procurement scenario (SKU, quantity, inventory, horizon) and receive AI-optimized recommendations with adjustable optimization weights.

### Recommendations
Detailed breakdown of top-3 procurement options with supplier allocation tables and comparative explanations.

### Scenario Comparison
Side-by-side comparison of 2-4 scenarios with radar charts, metric tables, and Monte Carlo cost distribution overlays.

### Baseline Evaluation
Compare the AI-driven policy against baseline strategies (cheapest supplier, equal split, historical pattern). Includes sensitivity analysis across demand, price, and lead time variations.

## Models

| Model | Purpose | Method |
|-------|---------|--------|
| Demand Forecaster | Predict SKU-level daily demand | Gradient Boosting with lag features, day-of-week, seasonality |
| Supplier Risk | Profile supplier reliability | Parametric distribution fitting (lead times), empirical rates |
| Price Forecaster | Predict purchase prices | Rolling statistics with trend decomposition |
| Wastage Model | Estimate expiry/wastage risk | Analytical model: consumption rate vs shelf life |

## Simulation & Optimization

- **Monte Carlo Simulation**: 5,000 scenarios per procurement decision, sampling from learned demand/price/lead-time distributions
- **Scenario Engine**: Generates candidate decisions (single-supplier, multi-supplier splits at 70/30, 60/40, 50/50, timing variations)
- **Optimizer**: Weighted scoring across cost (40%), stockout risk (25%), wastage (20%), supply risk (15%) — weights are user-adjustable

## Example Output

> **Recommended Action:** Purchase 7,000 kg from Supplier S1 + 3,000 kg from Supplier S2
>
> **Expected Cost:** INR 28.45 lakh  
> **Stockout Risk:** 7%  
> **Expected Wastage:** 2.5%  
> **Supply Risk:** Medium  
> **Alternative:** Buy 10,000 kg from Supplier S2  
> **Why:** The recommended split provides a better cost-risk-wastage trade-off.

## Data

All data is synthetic, generated to represent realistic Indian food procurement patterns:
- **20 SKUs**: Milk powder, spices (turmeric, cumin, cardamom), grains (wheat flour, basmati rice), oils, pulses, nuts
- **10 Suppliers**: Varying reliability tiers (High/Medium/Low) across Indian states
- **5 Plants**: Delhi, Mumbai, Bangalore, Chennai, Kolkata
- **Realistic patterns**: Seasonality, demand spikes, supplier-specific lead times, price random walks, quality rejection rates

## Limitations

- Based on synthetic data — real-world patterns may differ
- Single-SKU optimization (no cross-SKU inventory effects)
- Supplier capacity constraints not enforced
- Models assume stationarity within forecast horizon
- Simplified baseline policies for comparison

## Tech Stack

- **Python 3.10+**
- **Data**: NumPy, Pandas, Faker
- **ML**: scikit-learn, statsmodels, SciPy
- **Simulation**: NumPy (vectorized Monte Carlo)
- **Dashboard**: Streamlit, Plotly
- **Visualization**: Matplotlib, Seaborn (EDA)
