import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import folium
from streamlit_folium import st_folium
import time
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="Agro-Ocean SIH",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Import custom modules
from utils.auth import check_authentication, logout
from utils.data_models import get_mock_alerts, get_recent_data
from utils.config import config

# Import pages directly
import pages.overview as overview
import pages.argo_overview as argo_overview
import pages.alerts as alerts  
import pages.route_optimization as route_optimization
import pages.ai_chat as ai_chat
import pages.settings as settings

def main():
    """Main application entry point"""
    
    # Initialize session state
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    if 'user' not in st.session_state:
        st.session_state.user = None
    if 'selected_bot' not in st.session_state:
        st.session_state.selected_bot = None
    if 'dark_mode' not in st.session_state:
        st.session_state.dark_mode = False
    if 'current_page' not in st.session_state:
        st.session_state.current_page = "Overview"
    
    # Check authentication - if not authenticated, show login page without sidebar
    if not st.session_state.authenticated:
        # Hide sidebar completely for login page
        st.markdown("""
        <style>
        .css-1d391kg {
            display: none;
        }
        section[data-testid="stSidebar"] {
            display: none;
        }
        .css-1lcbmhc.e1fqkh3o0 {
            margin-left: 0rem;
        }
        </style>
        """, unsafe_allow_html=True)
        
        # Apply theme for login page
        if st.session_state.dark_mode:
            st.markdown("""
            <style>
            .stApp {
                background-color: #0e1117;
                color: #fafafa;
            }
            .stMarkdown, .stMarkdown p, .stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {
                color: #fafafa !important;
            }
            .stTextInput > div > div > input {
                background-color: #262730;
                color: #fafafa;
                border: 1px solid #4a4a4a;
            }
            .stButton > button {
                background-color: #262730;
                color: #fafafa !important;
                border: 1px solid #4a4a4a;
            }
            .stExpander {
                background-color: #262730;
                border: 1px solid #4a4a4a;
            }
            .stExpander > div > div {
                color: #fafafa !important;
            }
            </style>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <style>
            .stApp {
                background-color: #ffffff;
                color: #262730;
            }
            .stMarkdown, .stMarkdown p, .stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {
                color: #262730 !important;
            }
            </style>
            """, unsafe_allow_html=True)
        
        show_login_page()
        return
    
    # Enhanced modern styling with responsive design
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    .stApp {
        font-family: 'Inter', sans-serif;
    }
    
    /* Hide sidebar completely */
    .css-1d391kg {
        display: none;
    }
    section[data-testid="stSidebar"] {
        display: none;
    }
    .css-1lcbmhc.e1fqkh3o0 {
        margin-left: 0rem;
    }
    
    /* Modern card styling */
    .metric-card {
        background: linear-gradient(145deg, #ffffff, #f8f9fa);
        border: 1px solid #e9ecef;
        border-radius: 12px;
        padding: 1.5rem;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
        transition: all 0.3s ease;
        margin-bottom: 1rem;
    }
    
    .metric-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(0, 0, 0, 0.1);
    }
    
    /* Enhanced buttons */
    .stButton > button {
        border-radius: 8px;
        border: none;
        font-weight: 500;
        transition: all 0.3s ease;
        padding: 0.5rem 1rem;
    }
    
    .stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
    }
    
    /* Navigation enhancement */
    .nav-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1rem 2rem;
        border-radius: 12px;
        margin-bottom: 2rem;
        box-shadow: 0 4px 20px rgba(102, 126, 234, 0.3);
    }
    
    /* Chart improvements */
    .stPlotlyChart {
        border-radius: 12px;
        overflow: hidden;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
    }
    
    /* Form styling */
    .stSelectbox, .stTextInput {
        margin-bottom: 1rem;
    }
    
    .stSelectbox > div > div {
        border-radius: 8px;
        border: 2px solid #e9ecef;
        transition: border-color 0.3s ease;
    }
    
    .stSelectbox > div > div:focus-within {
        border-color: #667eea;
    }
    
    /* Alert improvements */
    .stAlert {
        border-radius: 8px;
        border: none;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
    }
    
    /* Loading animations */
    @keyframes pulse {
        0% { opacity: 1; }
        50% { opacity: 0.5; }
        100% { opacity: 1; }
    }
    
    .loading {
        animation: pulse 2s infinite;
    }
    
    /* Responsive design */
    @media (max-width: 768px) {
        .nav-header {
            padding: 1rem;
            margin-bottom: 1rem;
        }
        
        .nav-header h1 {
            font-size: 1.5rem !important;
        }
        
        .metric-card {
            padding: 1rem;
            margin-bottom: 0.5rem;
        }
        
        .stTabs > div > div > div > div {
            font-size: 0.8rem;
            padding: 0.5rem 0.75rem;
        }
    }
    
    @media (max-width: 480px) {
        .nav-header h1 {
            font-size: 1.2rem !important;
        }
        
        .nav-header p {
            font-size: 0.9rem !important;
        }
        
        .metric-card {
            padding: 0.75rem;
        }
    }
    
    /* Enhanced tabs styling */
    .stTabs > div > div > div > div {
        background: linear-gradient(145deg, #f8f9fa, #ffffff);
        border: 1px solid #e9ecef;
        border-radius: 8px 8px 0 0;
        padding: 0.75rem 1.5rem;
        font-weight: 500;
        transition: all 0.3s ease;
    }
    
    .stTabs > div > div > div > div[aria-selected="true"] {
        background: linear-gradient(135deg, #667eea, #764ba2);
        color: white;
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Apply dark mode if enabled
    if st.session_state.dark_mode:
        st.markdown("""
        <style>
        .stApp {
            background-color: #0e1117;
            color: #fafafa;
        }
        .stMarkdown, .stMarkdown p, .stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown h4, .stMarkdown h5, .stMarkdown h6 {
            color: #fafafa !important;
        }
        .stText, .stCaption {
            color: #fafafa !important;
        }
        .stSelectbox > div > div {
            background-color: #262730;
            color: #fafafa;
            border: 1px solid #4a4a4a;
        }
        .stSelectbox > div > div > div {
            color: #fafafa;
        }
        .stTextInput > div > div > input {
            background-color: #262730;
            color: #fafafa;
            border: 1px solid #4a4a4a;
        }
        .stButton > button {
            background-color: #262730;
            color: #fafafa !important;
            border: 1px solid #4a4a4a;
        }
        .stButton > button:hover {
            background-color: #3a3a3a;
            border-color: #ffffff;
            color: #fafafa !important;
        }
        .stButton > button[data-baseweb="button"][kind="primary"] {
            background-color: #0068c9;
            color: #ffffff !important;
        }
        .stButton > button[data-baseweb="button"][kind="primary"]:hover {
            background-color: #0056b3;
            color: #ffffff !important;
        }
        .stMetric {
            background-color: #1e1e1e;
            padding: 1rem;
            border-radius: 0.5rem;
            border: 1px solid #4a4a4a;
        }
        .stMetric > div {
            color: #fafafa !important;
        }
        .stMetric label {
            color: #fafafa !important;
        }
        .stPlotlyChart {
            background-color: #1e1e1e;
        }
        .stDataFrame {
            background-color: #262730;
            color: #fafafa;
        }
        .stExpander {
            background-color: #262730;
            border: 1px solid #4a4a4a;
        }
        .stExpander > div > div {
            color: #fafafa !important;
        }
        .stChatMessage {
            background-color: #262730;
            border: 1px solid #4a4a4a;
        }
        .stChatMessage > div {
            color: #fafafa !important;
        }
        div[data-testid="stForm"] {
            background-color: #262730;
            border: 1px solid #4a4a4a;
        }
        div[data-testid="stForm"] > div {
            color: #fafafa !important;
        }
        .stAlert {
            background-color: #262730;
            color: #fafafa !important;
            border: 1px solid #4a4a4a;
        }
        </style>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <style>
        .stApp {
            background-color: #ffffff;
            color: #262730;
        }
        .stMarkdown, .stMarkdown p, .stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown h4, .stMarkdown h5, .stMarkdown h6 {
            color: #262730 !important;
        }
        .stText, .stCaption {
            color: #262730 !important;
        }
        .stSelectbox > div > div {
            background-color: #ffffff;
            color: #262730;
            border: 1px solid #ddd;
        }
        .stSelectbox > div > div > div {
            color: #262730;
        }
        .stTextInput > div > div > input {
            background-color: #ffffff;
            color: #262730;
            border: 1px solid #ddd;
        }
        .stButton > button {
            background-color: #ffffff;
            color: #262730 !important;
            border: 1px solid #ddd;
        }
        .stButton > button:hover {
            background-color: #f0f0f0;
            border-color: #999;
            color: #262730 !important;
        }
        .stButton > button[data-baseweb="button"][kind="primary"] {
            background-color: #0068c9;
            color: #ffffff !important;
        }
        .stButton > button[data-baseweb="button"][kind="primary"]:hover {
            background-color: #0056b3;
            color: #ffffff !important;
        }
        .stMetric {
            background-color: #ffffff;
            padding: 1rem;
            border-radius: 0.5rem;
            border: 1px solid #ddd;
        }
        .stMetric > div {
            color: #262730 !important;
        }
        .stMetric label {
            color: #262730 !important;
        }
        .stPlotlyChart {
            background-color: #ffffff;
        }
        .stDataFrame {
            background-color: #ffffff;
            color: #262730;
        }
        .stExpander {
            background-color: #ffffff;
            border: 1px solid #ddd;
        }
        .stExpander > div > div {
            color: #262730 !important;
        }
        .stChatMessage {
            background-color: #ffffff;
            border: 1px solid #ddd;
        }
        .stChatMessage > div {
            color: #262730 !important;
        }
        div[data-testid="stForm"] {
            background-color: #ffffff;
            border: 1px solid #ddd;
        }
        div[data-testid="stForm"] > div {
            color: #262730 !important;
        }
        .stAlert {
            background-color: #ffffff;
            color: #262730 !important;
            border: 1px solid #ddd;
        }
        </style>
        """, unsafe_allow_html=True)
    
    
    # Enhanced header with modern design and loading state
    st.markdown("""
    <div style="
        padding: 2rem;
        border-radius: 15px;
        margin-bottom: 2rem;
        text-align: center;
    ">
        <h1 style="margin: 0; font-size: 2rem; font-weight: 600;">🌊 Agro-Ocean SIH Dashboard</h1>
        <p style="margin: 0.5rem 0 0 0; opacity: 0.7;">Real-time oceanographic data visualization and analysis platform</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Success notification for completed UI improvements
    if 'ui_improved' not in st.session_state:
        st.success("✨ UI/UX improvements have been applied! Enjoy the modern interface.")
        st.session_state.ui_improved = True
    
    # Simple button-based navigation
    st.markdown("### Navigation")
    col1, col2, col3, col4, col5, col6 = st.columns(6)
    
    with col1:
        if st.button("� Overview", use_container_width=True, type="primary" if st.session_state.current_page == "Overview" else "secondary"):
            st.session_state.current_page = "Overview"
            st.rerun()
    
    with col2:
        if st.button("🌊 ARGO Data", use_container_width=True, type="primary" if st.session_state.current_page == "ARGO Overview" else "secondary"):
            st.session_state.current_page = "ARGO Overview"
            st.rerun()
    
    with col3:
        if st.button("🚨 Alerts", use_container_width=True, type="primary" if st.session_state.current_page == "Alerts" else "secondary"):
            st.session_state.current_page = "Alerts"
            st.rerun()
    
    with col4:
        if st.button("🗺️ Routes", use_container_width=True, type="primary" if st.session_state.current_page == "Route Optimization" else "secondary"):
            st.session_state.current_page = "Route Optimization"
            st.rerun()
    
    with col5:
        if st.button("🤖 AI Chat", use_container_width=True, type="primary" if st.session_state.current_page == "AI Chat" else "secondary"):
            st.session_state.current_page = "AI Chat"
            st.rerun()
    
    with col6:
        if st.button("⚙️ Settings", use_container_width=True, type="primary" if st.session_state.current_page == "Settings" else "secondary"):
            st.session_state.current_page = "Settings"
            st.rerun()
    
    st.markdown("---")
    
    # Display the selected page
    try:
        if st.session_state.current_page == "Overview":
            overview.show_page()
        elif st.session_state.current_page == "ARGO Overview":
            argo_overview.show_real_argo_overview()
        elif st.session_state.current_page == "Alerts":
            alerts.show_page()
        elif st.session_state.current_page == "Route Optimization":
            route_optimization.show_page()
        elif st.session_state.current_page == "AI Chat":
            ai_chat.show_page()
        elif st.session_state.current_page == "Settings":
            settings.show_page()
        else:
            st.error(f"Page '{st.session_state.current_page}' not found.")
    except Exception as e:
        st.error(f"Error loading page '{st.session_state.current_page}': {str(e)}")
        import traceback
        st.code(traceback.format_exc())
    
    # User info and controls footer
    st.markdown("---")
    col1, col2, col3 = st.columns([3, 1, 1])
    
    with col1:
        if st.session_state.user:
            st.markdown(f"**Welcome, {st.session_state.user['name']}** ({st.session_state.user['role'].replace('_', ' ').title()})")
    
    with col2:
        # Dark mode toggle
        dark_mode_label = "🌙 Dark" if not st.session_state.dark_mode else "☀️ Light"
        if st.button(dark_mode_label, use_container_width=True):
            st.session_state.dark_mode = not st.session_state.dark_mode
            st.rerun()
    
    with col3:
        if st.button("🚪 Logout", use_container_width=True, type="secondary"):
            logout()
            st.rerun()

def show_login_page():
    """Display the login page"""
    # Dark mode toggle for login page
    col_left, col_right = st.columns([4, 1])
    with col_right:
        dark_mode_label = "Dark Mode" if not st.session_state.dark_mode else "Light Mode"
        if st.button(dark_mode_label, key="login_dark_mode"):
            st.session_state.dark_mode = not st.session_state.dark_mode
            st.rerun()
    
    # Center the content with better spacing
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Main title with custom styling
    title_color = "#4A90E2" if not st.session_state.dark_mode else "#6BB6FF"
    subtitle_color = "#666" if not st.session_state.dark_mode else "#ccc"
    
    st.markdown(f"""
    <div style="text-align: center; padding: 2rem 0;">
        <h1 style="color: {title_color}; font-size: 3rem; margin-bottom: 0.5rem;">Agro-Ocean SIH Platform</h1>
        <h3 style="color: {subtitle_color}; font-weight: 300; margin-bottom: 2rem;">Advanced Ocean Monitoring & Agricultural Intelligence</h3>
    </div>
    """, unsafe_allow_html=True)
    
    # Create centered login form
    col1, col2, col3 = st.columns([1, 1, 1])
    
    with col2:
        # Login form container with theme-aware styling
        bg_color = "white" if not st.session_state.dark_mode else "#262730"
        text_color = "#333" if not st.session_state.dark_mode else "#fafafa"
        border_color = "rgba(0, 0, 0, 0.1)" if not st.session_state.dark_mode else "rgba(255, 255, 255, 0.1)"
        
        st.markdown(f"""
        <div style="background: {bg_color}; padding: 2rem; border-radius: 10px; box-shadow: 0 4px 6px {border_color}; margin: 1rem 0; border: 1px solid {border_color};">
        """, unsafe_allow_html=True)
        
        st.markdown("### Login to your account")
        
        with st.form("login_form"):
            email = st.text_input("Email", placeholder="Enter your email")
            password = st.text_input("Password", type="password", placeholder="Enter your password")
            
            submitted = st.form_submit_button("Login", use_container_width=True, type="primary")
            
            if submitted:
                if check_authentication(email, password):
                    st.success("Login successful!")
                    time.sleep(1)
                    st.rerun()
                else:
                    st.error("Invalid credentials. Please try again.")
        
        st.markdown("</div>", unsafe_allow_html=True)
        
        # Demo accounts info
        with st.expander("Demo Accounts"):
            st.markdown("""
            **Available demo accounts:**
            - **Researcher**: researcher@agro-ocean.com / password123
            - **Weather Analyst**: analyst@agro-ocean.com / password123
            - **Marine Authority**: authority@agro-ocean.com / password123
            - **Fleet Manager**: fleet@agro-ocean.com / password123
            """)
    
    # Platform features section
    st.markdown("<br><br>", unsafe_allow_html=True)
    st.markdown("### Platform Features")
    
    # Features in columns
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        **Real-time Monitoring**
        - Agro-Bot fleet management
        - Live sensor data
        - Status tracking
        """)
        
    with col2:
        st.markdown("""
        **Ocean Analytics**
        - Environmental data visualization
        - Temperature & salinity tracking
        - Pollution monitoring
        """)
        
    with col3:
        st.markdown("""
        **AI-Powered Features**
        - Intelligent alerts
        - Route optimization
        - Chat assistant
        """)

if __name__ == "__main__":
    main()