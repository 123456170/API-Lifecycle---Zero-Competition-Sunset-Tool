import streamlit as st
import pandas as pd
from datetime import datetime
import json

# Mock data for API Sunset
def generate_mock_data():
    deprecated_endpoints = [
        "/api/v1/users/old",
        "/api/v1/orders/legacy",
        "/api/v2/products/deprecated",
        "/api/v1/payments/zombie"
    ]
    
    consumers = {
        "/api/v1/users/old": [
            {"service": "auth-service", "team": "Identity", "calls_per_day": 450, "last_call": "2026-06-20", "language": "Python"},
            {"service": "mobile-app-backend", "team": "Mobile", "calls_per_day": 120, "last_call": "2026-06-21", "language": "JavaScript"}
        ],
        "/api/v1/orders/legacy": [
            {"service": "order-processor", "team": "Fulfillment", "calls_per_day": 890, "last_call": "2026-06-22", "language": "Java"},
            {"service": "web-frontend", "team": "Frontend", "calls_per_day": 30, "last_call": "2026-05-15", "language": "TypeScript"}
        ],
        "/api/v2/products/deprecated": [
            {"service": "catalog-service", "team": "Product", "calls_per_day": 5, "last_call": "2026-03-10", "language": "Python"}
        ],
        "/api/v1/payments/zombie": []
    }
    
    new_endpoints = {
        "/api/v1/users/old": "/api/v2/users",
        "/api/v1/orders/legacy": "/api/v3/orders",
        "/api/v2/products/deprecated": "/api/v3/products",
        "/api/v1/payments/zombie": "/api/v2/payments"
    }
    
    return deprecated_endpoints, consumers, new_endpoints

st.set_page_config(page_title="API Sunset Manager", layout="wide")
st.title("🔄 API Lifecycle - Zero Competition Sunset Tool")
st.markdown("**Safely sunset deprecated APIs without breaking a single consumer.**")

deprecated_endpoints, consumers_dict, new_endpoints = generate_mock_data()

# Sidebar
st.sidebar.header("Sunset Controls")
selected_endpoint = st.sidebar.selectbox("Analyze Deprecated Endpoint", deprecated_endpoints)

if st.sidebar.button("Generate Complete Sunset Plan"):
    full_plan = {}
    for ep in deprecated_endpoints:
        cons = consumers_dict.get(ep, [])
        calls = [c["calls_per_day"] for c in cons]
        last_calls = [datetime.fromisoformat(c["last_call"]) for c in cons] if cons else []
        days_since = (datetime.now() - max(last_calls)).days if last_calls else 200
        
        risk_level = "CRITICAL" if max(calls, default=0) > 100 else "ZOMBIE" if days_since > 90 else "MEDIUM"
        
        full_plan[ep] = {
            "consumer_inventory": cons,
            "risk_level": risk_level,
            "migration_guide": f"1. Replace calls to {ep} with {new_endpoints[ep]}\n2. Update auth if needed.\nExample in {cons[0]['language'] if cons else 'Python'}: requests.get('{new_endpoints[ep]}')",
            "sunset_timeline": "4 weeks" if risk_level == "CRITICAL" else "1 week",
            "communication_plan": f"Hi {cons[0]['team'] if cons else 'Team'}, please migrate {ep} by EOW. Migration guide attached.",
            "rollback_trigger": "Error rate spike > 0.5% or consumer feedback"
        }
    st.session_state.full_plan = full_plan
    st.success("✅ Full Sunset Plan Generated!")

# Main area
st.subheader(f"📍 Detailed Analysis: {selected_endpoint}")
cons = consumers_dict.get(selected_endpoint, [])
if cons:
    df = pd.DataFrame(cons)
    st.dataframe(df, use_container_width=True)
else:
    st.warning("🪦 ZOMBIE ENDPOINT - No activity in 90+ days")

new_ep = new_endpoints.get(selected_endpoint, "N/A")
st.success(f"**Target Migration:** {new_ep}")

if st.button("Get Migration Guide & Timeline"):
    if selected_endpoint in st.session_state.get('full_plan', {}):
        st.json(st.session_state.full_plan[selected_endpoint])
    else:
        st.info("Generate full plan first from sidebar")

# Dashboard
st.header("📊 Overall Sunset Dashboard")
if 'full_plan' in st.session_state:
    plan = st.session_state.full_plan
    total_deps = len(plan)
    zombies = sum(1 for v in plan.values() if v["risk_level"] == "ZOMBIE")
    critical = sum(1 for v in plan.values() if v["risk_level"] == "CRITICAL")
    
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Deprecated", total_deps)
    col2.metric("Zombies (Remove Now)", zombies)
    col3.metric("Critical Risk", critical)
    
    st.write("**Projected Completion:** 3 weeks")
    if st.checkbox("Show Full JSON Plan"):
        st.json(plan)
else:
    st.info("👈 Use sidebar to generate the plan")

st.caption("Demo Streamlit App • Mock data • Built for API deprecation management")