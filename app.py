"""Streamlit application entry point for QxVault Dashboard.

The file sets up the page, initializes required session state keys, renders the
sidebar navigation component and displays the currently selected page.
"""

import streamlit as st

from dashboard.components.header import render_header
from dashboard.components.sidebar import render_sidebar
from dashboard.pages.dashboard import render_dashboard_page
from dashboard.pages.create_secret import render_create_secret_page
from dashboard.pages.secret_details import render_secret_details_page
from dashboard.pages.update_secret import render_update_secret_page
from dashboard.pages.architecture import render_architecture_page
from dashboard.pages.benchmark import render_benchmark_page

# ----------------------------------------------------------------------
# Streamlit configuration
# ----------------------------------------------------------------------
st.set_page_config(page_title="QxVault Dashboard", layout="wide")

# Apply the enterprise design system (global CSS & tokens)
from dashboard.theme import apply_theme
apply_theme()

# ----------------------------------------------------------------------
# Session state defaults – ensure keys exist before first render
# ----------------------------------------------------------------------
if "selected_page" not in st.session_state:
    st.session_state["selected_page"] = "dashboard"
if "selected_secret_id" not in st.session_state:
    st.session_state["selected_secret_id"] = None

# ----------------------------------------------------------------------
# Render global UI elements
# ----------------------------------------------------------------------
render_header()
render_sidebar()

# ----------------------------------------------------------------------
# Page routing – call the appropriate page renderer based on navigation state
# ----------------------------------------------------------------------
page = st.session_state["selected_page"]
if page == "dashboard":
    render_dashboard_page()
elif page == "create_secret":
    render_create_secret_page()
elif page == "secret_details":
    render_secret_details_page()
elif page == "update_secret":
    render_update_secret_page()
elif page == "architecture":
    render_architecture_page()
elif page == "benchmark":
    render_benchmark_page()
else:
    st.error(f"Unknown page: {page}")
