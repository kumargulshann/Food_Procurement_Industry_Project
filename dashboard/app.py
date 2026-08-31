import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st
from dashboard.utils import get_or_create_recommender, get_or_run_default_simulation

st.set_page_config(page_title="Procurement Intelligence", layout="wide", page_icon="📦")

# Initialize models and default simulation into session state
recommender = get_or_create_recommender()
get_or_run_default_simulation(recommender)

pages = {
    "AI Dashboard": [
        st.Page("pages/01_overview.py", title="Overview", icon="📊", default=True),
        st.Page("pages/02_whatif_simulator.py", title="What-If Simulator", icon="🎛️"),
        st.Page("pages/03_recommendations.py", title="Recommendations", icon="💡"),
        st.Page("pages/04_scenario_comparison.py", title="Scenario Comparison", icon="⚖️"),
        st.Page("pages/05_baseline_evaluation.py", title="Baseline Evaluation", icon="📈"),
    ]
}

pg = st.navigation(pages)
pg.run()
