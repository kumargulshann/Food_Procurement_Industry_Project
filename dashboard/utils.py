import sys
from pathlib import Path
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.recommendation.recommender import ProcurementRecommender

@st.cache_resource(show_spinner="Loading datasets and training AI models...")
def get_recommender():
    """
    Initializes and trains the ProcurementRecommender once per server lifetime.
    """
    rec = ProcurementRecommender(data_dir=str(PROJECT_ROOT / 'data' / 'raw'))
    rec.load_and_train_models()
    return rec

def get_or_create_recommender():
    """
    Safely retrieves the recommender instance from session state or loads it from cache.
    """
    if 'recommender' not in st.session_state or st.session_state['recommender'] is None:
        st.session_state['recommender'] = get_recommender()
    return st.session_state['recommender']

def get_or_run_default_simulation(recommender=None):
    """
    Retrieves the last simulation result or automatically executes a default simulation
    so that all downstream pages have immediate data to display.
    """
    if 'last_result' in st.session_state and st.session_state['last_result'] is not None:
        return st.session_state['last_result']

    if recommender is None:
        recommender = get_or_create_recommender()

    try:
        options = recommender.get_available_options()
        sku_id = options.get('skus', ['SKU001'])[0] if options.get('skus') else 'SKU001'
        plant_id = options.get('plants', ['PLT001'])[0] if options.get('plants') else 'PLT001'
        result = recommender.recommend(
            sku_id=sku_id,
            required_quantity=10000,
            current_inventory=4000,
            horizon_days=7,
            plant_id=plant_id
        )
        st.session_state['last_result'] = result
        st.session_state['last_sku_id'] = sku_id
        st.session_state['last_plant_id'] = plant_id
        st.session_state['last_weights'] = {
            'cost': 0.40,
            'stockout': 0.25,
            'wastage': 0.20,
            'supply_risk': 0.15,
        }
        st.session_state['last_signature'] = {
            'sku_id': sku_id,
            'plant_id': plant_id,
            'required_quantity': 10000,
            'current_inventory': 4000,
            'horizon_days': 7,
            'weights': st.session_state['last_weights'],
        }
        return result
    except Exception as e:
        return None
