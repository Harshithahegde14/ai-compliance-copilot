"""
AI Compliance Co-pilot - Fancy Streamlit Frontend
A sophisticated, modern web application for regulatory compliance assistance
"""

import streamlit as st
import os
import sys
from datetime import datetime
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent))

try:
    from src.rag_pipeline import AdvancedRAGPipeline, ENABLE_LLM, ENABLE_LLM_RERANK, ENABLE_FUZZY
except ImportError:
    st.error("Could not import RAG pipeline. Please check your installation.")
    st.stop()
from src.utils import load_history, save_history, log_feedback, get_document_stats, get_live_feed

# Page configuration
st.set_page_config(
    page_title="AI Compliance Co-pilot",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for fancy styling
def load_custom_css():
    st.markdown("""
    <style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=Poppins:wght@400;500;600;700;800&display=swap');
    
    /* Global Styles */
    * {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    }
    
    /* Main Container - Modern gradient background */
    .main {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #334155 100%);
        min-height: 100vh;
    }
    
    /* Sidebar Styling - Glassmorphism effect */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, 
            rgba(15, 23, 42, 0.95) 0%, 
            rgba(30, 41, 59, 0.95) 50%,
            rgba(51, 65, 85, 0.95) 100%);
        backdrop-filter: blur(20px);
        border-right: 1px solid rgba(148, 163, 184, 0.2);
        box-shadow: 4px 0 24px rgba(0, 0, 0, 0.3);
    }
    
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
        color: #f1f5f9;
    }
    
    /* Sidebar header with gradient accent */
    .sidebar-header {
        background: linear-gradient(135deg, #06b6d4 0%, #3b82f6 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    /* Radio button styling in sidebar */
    [data-testid="stSidebar"] .stRadio > div {
        gap: 8px;
    }
    
    [data-testid="stSidebar"] .stRadio > div > label {
        background: rgba(148, 163, 184, 0.1);
        border: 1px solid rgba(148, 163, 184, 0.2);
        border-radius: 12px;
        padding: 12px 16px;
        margin: 4px 0;
        transition: all 0.3s ease;
        color: #e2e8f0;
        font-weight: 500;
    }
    
    [data-testid="stSidebar"] .stRadio > div > label:hover {
        background: rgba(59, 130, 246, 0.15);
        border-color: rgba(59, 130, 246, 0.4);
        transform: translateX(4px);
    }
    
    [data-testid="stSidebar"] .stRadio > div > label[data-baseweb="radio"] {
        background: linear-gradient(135deg, rgba(6, 182, 212, 0.2) 0%, rgba(59, 130, 246, 0.2) 100%);
        border-color: rgba(6, 182, 212, 0.5);
        box-shadow: 0 0 20px rgba(6, 182, 212, 0.3);
    }
    
    /* Header Styling */
    .stApp > header {
        background: rgba(255, 255, 255, 0.95);
        backdrop-filter: blur(10px);
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
    }
    
    /* Chat Message Styling - Modern design */
    .user-message {
        background: linear-gradient(135deg, #06b6d4 0%, #3b82f6 100%);
        color: white;
        padding: 20px 28px;
        border-radius: 18px 18px 4px 18px;
        margin: 16px 0;
        box-shadow: 0 8px 24px rgba(6, 182, 212, 0.4), 0 0 0 1px rgba(255, 255, 255, 0.1);
        animation: slideInRight 0.4s cubic-bezier(0.16, 1, 0.3, 1);
        border: 1px solid rgba(255, 255, 255, 0.2);
        line-height: 1.7;
    }
    
    .user-message strong {
        display: block;
        margin-bottom: 10px;
        font-size: 1.05em;
    }
    
    .ai-message {
        background: linear-gradient(135deg, rgba(241, 245, 249, 0.95) 0%, rgba(226, 232, 240, 0.95) 100%);
        backdrop-filter: blur(10px);
        color: #0f172a;
        padding: 24px 32px;
        border-radius: 18px 18px 18px 4px;
        margin: 16px 0;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.15), 0 0 0 1px rgba(148, 163, 184, 0.1);
        border-left: 4px solid #06b6d4;
        animation: slideInLeft 0.4s cubic-bezier(0.16, 1, 0.3, 1);
        line-height: 1.8;
        word-spacing: 0.05em;
        letter-spacing: 0.01em;
    }
    
    .ai-message p {
        margin: 12px 0;
        line-height: 1.8;
    }
    
    .ai-message strong {
        display: block;
        margin-bottom: 12px;
        font-size: 1.05em;
        color: #06b6d4;
    }
    
    .ai-message br {
        line-height: 1.6;
    }
    
    @keyframes slideInRight {
        from {
            opacity: 0;
            transform: translateX(20px);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }
    
    @keyframes slideInLeft {
        from {
            opacity: 0;
            transform: translateX(-20px);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }
    
    /* Citation Cards - Glass effect */
    .citation-card {
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.9) 0%, rgba(241, 245, 249, 0.9) 100%);
        backdrop-filter: blur(10px);
        border-radius: 14px;
        padding: 18px 20px;
        margin: 10px 0;
        border-left: 4px solid #06b6d4;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1), 0 0 0 1px rgba(148, 163, 184, 0.1);
        transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
    }
    
    .citation-card:hover {
        transform: translateY(-4px) translateX(4px);
        box-shadow: 0 12px 24px rgba(6, 182, 212, 0.2), 0 0 0 1px rgba(6, 182, 212, 0.3);
        border-left-color: #3b82f6;
    }
    
    /* Follow-up Buttons */
    .followup-button {
        background: linear-gradient(135deg, #06b6d4 0%, #3b82f6 100%);
        color: white;
        border: none;
        padding: 12px 24px;
        border-radius: 12px;
        margin: 6px;
        cursor: pointer;
        transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
        font-weight: 600;
        box-shadow: 0 4px 12px rgba(6, 182, 212, 0.3);
    }
    
    .followup-button:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 20px rgba(6, 182, 212, 0.5);
    }
    
    /* Stats Cards */
    .stat-card {
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.95) 0%, rgba(255, 255, 255, 0.85) 100%);
        backdrop-filter: blur(10px);
        border-radius: 16px;
        padding: 24px;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
        border: 1px solid rgba(255, 255, 255, 0.2);
        transition: transform 0.3s;
    }
    
    .stat-card:hover {
        transform: translateY(-4px);
    }
    
    /* Progress Bars - Modern glow effect */
    .progress-container {
        background: rgba(148, 163, 184, 0.2);
        border-radius: 12px;
        height: 10px;
        overflow: hidden;
        margin: 10px 0;
        box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.1);
    }
    
    .progress-fill {
        height: 100%;
        background: linear-gradient(90deg, #06b6d4 0%, #3b82f6 50%, #8b5cf6 100%);
        border-radius: 12px;
        transition: width 1.5s cubic-bezier(0.16, 1, 0.3, 1);
        box-shadow: 0 0 10px rgba(6, 182, 212, 0.5);
        position: relative;
    }
    
    .progress-fill::after {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.3), transparent);
        animation: shimmer 2s infinite;
    }
    
    @keyframes shimmer {
        0% { transform: translateX(-100%); }
        100% { transform: translateX(100%); }
    }
    
    /* Input Styling */
    .stTextInput > div > div > input {
        border-radius: 12px;
        border: 2px solid rgba(6, 182, 212, 0.3);
        padding: 12px 16px;
        transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
        background: rgba(255, 255, 255, 0.9);
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #06b6d4;
        box-shadow: 0 0 0 4px rgba(6, 182, 212, 0.1), 0 4px 12px rgba(6, 182, 212, 0.15);
        background: white;
    }
    
    /* Button Styling */
    .stButton > button {
        background: linear-gradient(135deg, #06b6d4 0%, #3b82f6 100%);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 12px 24px;
        font-weight: 600;
        transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
        box-shadow: 0 4px 12px rgba(6, 182, 212, 0.4);
    }
    
    .stButton > button:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 20px rgba(6, 182, 212, 0.5);
        background: linear-gradient(135deg, #0891b2 0%, #2563eb 100%);
    }
    
    /* Metrics Styling */
    .metric-container {
        text-align: center;
        padding: 20px;
    }
    
    .metric-value {
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #06b6d4 0%, #3b82f6 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    .metric-label {
        font-size: 0.9rem;
        color: #666;
        margin-top: 8px;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Sidebar Navigation */
    .sidebar .sidebar-content {
        background: transparent;
    }
    
    /* Custom Scrollbar */
    ::-webkit-scrollbar {
        width: 10px;
    }
    
    ::-webkit-scrollbar-track {
        background: rgba(148, 163, 184, 0.1);
        border-radius: 5px;
    }
    
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(135deg, #06b6d4 0%, #3b82f6 100%);
        border-radius: 5px;
        border: 2px solid rgba(148, 163, 184, 0.1);
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: linear-gradient(135deg, #0891b2 0%, #2563eb 100%);
    }
    
    /* Sidebar Metrics Styling */
    [data-testid="stSidebar"] .stMetric {
        background: rgba(148, 163, 184, 0.1);
        padding: 12px;
        border-radius: 10px;
        border: 1px solid rgba(148, 163, 184, 0.2);
    }
    
    [data-testid="stSidebar"] .stMetric > div > div:first-child {
        color: #06b6d4;
        font-weight: 700;
        font-size: 1.5rem;
    }
    
    [data-testid="stSidebar"] .stMetric > div > div:last-child {
        color: rgba(226, 232, 240, 0.8);
    }
    
    /* Sidebar Expander Styling */
    [data-testid="stSidebar"] .streamlit-expanderHeader {
        background: rgba(148, 163, 184, 0.1);
        border-radius: 10px;
        padding: 12px;
        color: #e2e8f0;
        font-weight: 600;
        border: 1px solid rgba(148, 163, 184, 0.2);
    }
    
    [data-testid="stSidebar"] .streamlit-expanderHeader:hover {
        background: rgba(6, 182, 212, 0.15);
        border-color: rgba(6, 182, 212, 0.4);
    }
    
    /* Checkbox Styling in Sidebar */
    [data-testid="stSidebar"] .stCheckbox label {
        color: #e2e8f0;
        font-weight: 500;
    }
    
    /* Divider Styling */
    [data-testid="stSidebar"] hr {
        border-color: rgba(148, 163, 184, 0.2);
        margin: 20px 0;
    }
    
    /* Main content area background */
    .stApp {
        background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
    }
    
    /* Live Feed Styling in Sidebar */
    [data-testid="stSidebar"] .stAlert {
        background: rgba(148, 163, 184, 0.15);
        border-left: 3px solid #06b6d4;
        color: #e2e8f0 !important;
        border-radius: 8px;
        padding: 12px;
        margin: 8px 0;
    }
    
    [data-testid="stSidebar"] .stAlert > div {
        color: #e2e8f0 !important;
    }
    
    [data-testid="stSidebar"] .stAlert > div > div {
        color: #e2e8f0 !important;
    }
    
    [data-testid="stSidebar"] .stInfo {
        background: rgba(6, 182, 212, 0.2);
        border-left: 3px solid #06b6d4;
        color: #e2e8f0 !important;
    }
    
    [data-testid="stSidebar"] .stWarning {
        background: rgba(251, 191, 36, 0.2);
        border-left: 3px solid #fbbf24;
        color: #fef3c7 !important;
    }
    
    [data-testid="stSidebar"] .stSuccess {
        background: rgba(34, 197, 94, 0.2);
        border-left: 3px solid #22c55e;
        color: #dcfce7 !important;
    }
    
    [data-testid="stSidebar"] .stError {
        background: rgba(239, 68, 68, 0.2);
        border-left: 3px solid #ef4444;
        color: #fee2e2 !important;
    }
    
    [data-testid="stSidebar"] .stCaption {
        color: rgba(226, 232, 240, 0.7) !important;
        font-size: 0.75rem;
    }
    </style>
    """, unsafe_allow_html=True)


# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "rag_pipeline" not in st.session_state:
    st.session_state.rag_pipeline = None
if "show_citations" not in st.session_state:
    st.session_state.show_citations = True
if "initialized" not in st.session_state:
    st.session_state.initialized = False

# Initialize RAG pipeline
def init_rag_pipeline():
    # Force reinitialization if needed (to pick up new database)
    if st.session_state.rag_pipeline is None or st.session_state.get("force_reinit", False):
        with st.spinner("🔧 Initializing AI Compliance Co-pilot..."):
            try:
                st.session_state.rag_pipeline = AdvancedRAGPipeline()
                st.session_state.initialized = True
                st.session_state.force_reinit = False
            except Exception as e:
                st.error(f"Error initializing pipeline: {e}")
                st.session_state.rag_pipeline = None

# Load custom CSS
load_custom_css()

# Sidebar Navigation
with st.sidebar:
    st.markdown("""
    <div style='text-align: center; padding: 30px 20px; background: linear-gradient(135deg, rgba(6, 182, 212, 0.1) 0%, rgba(59, 130, 246, 0.1) 100%); 
                border-radius: 16px; margin-bottom: 30px; border: 1px solid rgba(6, 182, 212, 0.2);'>
        <div style='font-size: 3.5rem; margin-bottom: 10px; filter: drop-shadow(0 4px 8px rgba(6, 182, 212, 0.3));'>🛡️</div>
        <h2 class='sidebar-header' style='margin: 10px 0 5px 0; font-size: 1.8rem; font-weight: 800; 
            background: linear-gradient(135deg, #06b6d4 0%, #3b82f6 100%);
            -webkit-background-clip: text; -webkit-text-fill-color: transparent;'>AI Compliance</h2>
        <p style='color: rgba(226, 232, 240, 0.8); margin: 0; font-size: 0.95rem; font-weight: 500; 
            letter-spacing: 1px; text-transform: uppercase;'>Co-pilot</p>
    </div>
    """, unsafe_allow_html=True)
    
    page = st.radio(
        "Navigation",
        ["💬 Chat", "📊 History", "📚 Resources", "⚙️ Settings"],
        label_visibility="collapsed"
    )
    
    st.markdown("---")
    
    # Settings in sidebar
    st.session_state.show_citations = st.checkbox(
        "📎 Show Citations",
        value=st.session_state.show_citations,
        help="Toggle citation visibility for AI responses"
    )
    
    st.markdown("---")
    
    # Admin Section
    with st.expander("🔧 Admin Tools", expanded=False):
        st.markdown("### Upload Documents")
        uploaded_file = st.file_uploader(
            "Upload PDF",
            type=["pdf"],
            help="Upload a new policy or regulation document"
        )
        
        doc_scope = st.radio(
            "Document Scope",
            ["Internal Policy", "External Regulation"],
            key="doc_scope"
        )
        
        if st.button("🔄 Rebuild Knowledge Base", use_container_width=True):
            if uploaded_file:
                # Save uploaded file
                save_path = f"./{uploaded_file.name}"
                with open(save_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())
                st.success(f"✅ Saved: {uploaded_file.name}")
                st.info("💡 Run 'python ingest.py' to process the document")
            else:
                st.warning("Please upload a PDF first")
    
    st.markdown("---")
    
    # Stats Card
    stats = get_document_stats()
    st.markdown("### 📊 Knowledge Base")
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Internal", stats["internal_count"])
    with col2:
        st.metric("External", stats["external_count"])
    
    # Coverage bars with enhanced styling
    st.markdown(f"""
    <div style='margin-top: 15px; padding: 16px; background: rgba(148, 163, 184, 0.1); border-radius: 12px; 
                border: 1px solid rgba(148, 163, 184, 0.2);'>
        <p style='color: rgba(226, 232, 240, 0.9); font-size: 0.75rem; margin: 0 0 8px 0; 
            font-weight: 600; text-transform: uppercase; letter-spacing: 0.5px;'>
            📊 Internal Coverage: {stats["internal_coverage"]}%
        </p>
        <div class='progress-container'>
            <div class='progress-fill' style='width: {stats["internal_coverage"]}%;'></div>
        </div>
        <p style='color: rgba(226, 232, 240, 0.9); font-size: 0.75rem; margin: 12px 0 8px 0; 
            font-weight: 600; text-transform: uppercase; letter-spacing: 0.5px;'>
            📊 External Coverage: {stats["external_coverage"]}%
        </p>
        <div class='progress-container'>
            <div class='progress-fill' style='width: {stats["external_coverage"]}%;'></div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Live Feed - Dynamic updates
    with st.expander("📰 Live Feed", expanded=True):
        feed_items = get_live_feed()
        
        if feed_items:
            for item in feed_items:
                icon = item.get("icon", "📌")
                message = item.get("message", "")
                severity = item.get("severity", "info")
                timestamp = item.get("timestamp", "")
                
                # Style based on severity with proper visibility
                link = item.get("link", "")
                link_attr = f'href="{link}" target="_blank"' if link else ''
                
                if severity == "warning":
                    st.markdown(f"""
                    <div style='background: rgba(251, 191, 36, 0.2); border-left: 3px solid #fbbf24; 
                                padding: 10px 12px; margin: 6px 0; border-radius: 6px; 
                                color: #fef3c7; cursor: {'pointer' if link else 'default'};'
                                {'onclick="window.open(\'' + link + '\', \'_blank\')"' if link else ''}>
                        <strong>{icon} {message}</strong>
                        {'🔗' if link else ''}
                    </div>
                    """, unsafe_allow_html=True)
                elif severity == "success":
                    st.markdown(f"""
                    <div style='background: rgba(34, 197, 94, 0.2); border-left: 3px solid #22c55e; 
                                padding: 10px 12px; margin: 6px 0; border-radius: 6px; 
                                color: #dcfce7; cursor: {'pointer' if link else 'default'};'
                                {'onclick="window.open(\'' + link + '\', \'_blank\')"' if link else ''}>
                        <strong>{icon} {message}</strong>
                        {'🔗' if link else ''}
                    </div>
                    """, unsafe_allow_html=True)
                elif severity == "error":
                    st.markdown(f"""
                    <div style='background: rgba(239, 68, 68, 0.2); border-left: 3px solid #ef4444; 
                                padding: 10px 12px; margin: 6px 0; border-radius: 6px; 
                                color: #fee2e2; cursor: {'pointer' if link else 'default'};'
                                {'onclick="window.open(\'' + link + '\', \'_blank\')"' if link else ''}>
                        <strong>{icon} {message}</strong>
                        {'🔗' if link else ''}
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    # Info style - typically for financial news
                    st.markdown(f"""
                    <div style='background: rgba(6, 182, 212, 0.2); border-left: 3px solid #06b6d4; 
                                padding: 10px 12px; margin: 6px 0; border-radius: 6px; 
                                color: #e2e8f0; cursor: {'pointer' if link else 'default'};'
                                {'onclick="window.open(\'' + link + '\', \'_blank\')"' if link else ''}>
                        <strong>{icon} {message}</strong>
                        {'🔗' if link else ''}
                    </div>
                    """, unsafe_allow_html=True)
                
                # Show timestamp if available
                if timestamp:
                    st.markdown(f"""
                    <div style='color: rgba(226, 232, 240, 0.7); font-size: 0.75rem; 
                                padding-left: 15px; margin-top: -4px; margin-bottom: 8px;'>
                        📅 {timestamp}
                    </div>
                    """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div style='background: rgba(148, 163, 184, 0.15); border-left: 3px solid #06b6d4; 
                        padding: 10px 12px; margin: 6px 0; border-radius: 6px; color: #e2e8f0;'>
                <strong>📌 No recent updates. All systems operational.</strong>
            </div>
            """, unsafe_allow_html=True)
        
        # Auto-refresh indicator
        st.markdown("""
        <div style='color: rgba(226, 232, 240, 0.6); font-size: 0.7rem; margin-top: 8px; 
                    font-style: italic;'>
            🔄 Feed updates automatically when documents are added or database is refreshed
        </div>
        """, unsafe_allow_html=True)

# Main Content Area
if page == "💬 Chat":
    init_rag_pipeline()
    
    # Header with modern design
    st.markdown("""
    <div style='text-align: center; padding: 40px 20px; background: linear-gradient(135deg, rgba(6, 182, 212, 0.05) 0%, rgba(59, 130, 246, 0.05) 100%);
                border-radius: 20px; margin-bottom: 30px; border: 1px solid rgba(148, 163, 184, 0.2);'>
        <h1 style='font-size: 3.5rem; background: linear-gradient(135deg, #06b6d4 0%, #3b82f6 100%);
                    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
                    margin: 0; font-weight: 800; letter-spacing: -1px;'>AI Compliance Co-pilot</h1>
        <p style='color: #64748b; font-size: 1.2rem; margin-top: 12px; font-weight: 500;'>
            Your intelligent assistant for regulatory compliance
        </p>
        <div style='width: 60px; height: 4px; background: linear-gradient(90deg, #06b6d4 0%, #3b82f6 100%);
                    border-radius: 2px; margin: 16px auto;'></div>
    </div>
    """, unsafe_allow_html=True)
    
    # Chat Container
    chat_container = st.container()
    
    with chat_container:
        # Display chat history
        for message in st.session_state.messages:
            if message["role"] == "user":
                user_content = message["content"]
                st.markdown(f"""
                <div class='user-message'>
                    <strong>You:</strong>
                    <div style='margin-top: 12px; white-space: pre-wrap; word-wrap: break-word; line-height: 1.7;'>{user_content}</div>
                </div>
                """, unsafe_allow_html=True)
            else:
                # Format the answer content with better spacing
                content = message["content"]
                # Replace double newlines with proper paragraph breaks
                content = content.replace('\n\n', '\n\n')
                # Ensure proper spacing around bullet points and numbered lists
                content = content.replace('\n•', '\n\n•')
                content = content.replace('\n-', '\n\n-')
                content = content.replace('\n1.', '\n\n1.')
                content = content.replace('\n2.', '\n\n2.')
                content = content.replace('\n3.', '\n\n3.')
                
                answer_html = f"""
                <div class='ai-message'>
                    <strong>🛡️ Compliance Assistant:</strong>
                    <div style='margin-top: 16px; white-space: pre-wrap; word-wrap: break-word;'>{content}</div>
                </div>
                """
                st.markdown(answer_html, unsafe_allow_html=True)
                
                # Citations
                if message.get("citations") and st.session_state.show_citations:
                    with st.expander("📚 Citations", expanded=False):
                        for citation in message["citations"]:
                            st.markdown(f"""
                            <div class='citation-card'>
                                <strong>#{citation['id']}</strong> {citation['source']} (Page {citation['page']})<br>
                                <small style='color: #666;'>{citation['text']}</small>
                            </div>
                            """, unsafe_allow_html=True)
                
                # Follow-ups
                if message.get("followups"):
                    st.markdown("**Suggested Follow-ups:**")
                    followup_cols = st.columns(len(message["followups"]))
                    for i, followup in enumerate(message["followups"]):
                        if followup_cols[i].button(followup, key=f"followup_{message['timestamp']}_{i}", use_container_width=True):
                            # Add followup as new query
                            if st.session_state.rag_pipeline:
                                st.session_state.messages.append({"role": "user", "content": followup})
                                with st.spinner("🔍 Analyzing compliance documents..."):
                                    try:
                                        response = st.session_state.rag_pipeline.query(
                                            followup,
                                            show_citations=st.session_state.show_citations
                                        )
                                        save_history(followup, response["answer"], response)
                                        timestamp = datetime.now().isoformat()
                                        st.session_state.messages.append({
                                            "role": "assistant",
                                            "content": response["answer"],
                                            "citations": response.get("citations", []),
                                            "followups": response.get("followups", []),
                                            "question": followup,
                                            "timestamp": timestamp
                                        })
                                        st.rerun()
                                    except Exception as e:
                                        st.error(f"Error: {e}")
                
                # Feedback buttons (except for greeting)
                if message.get("timestamp") and message["timestamp"] != "greeting":
                    col1, col2 = st.columns([1, 10])
                    with col1:
                        if st.button("👍", key=f"positive_{message['timestamp']}"):
                            log_feedback(message.get("question", ""), message["content"], "positive")
                            st.success("Feedback recorded!")
                    with col2:
                        if st.button("👎", key=f"negative_{message['timestamp']}"):
                            log_feedback(message.get("question", ""), message["content"], "negative")
                            st.info("Thank you for your feedback!")
    
    # Show greeting if no messages yet
    if not st.session_state.messages:
        greeting_html = """
        <div class='ai-message'>
            <strong>🛡️ Compliance Assistant:</strong><br>
            Hello! I'm your AI Compliance Co-pilot. I can help you:<br>
            • Answer questions about RBI regulations and internal policies<br>
            • Compare regulations with your internal policies<br>
            • Detect conflicts and gaps<br>
            • Provide verifiable citations<br><br>
            <em>How can I assist you today?</em>
        </div>
        """
        st.markdown(greeting_html, unsafe_allow_html=True)
    
    # Chat Input
    user_query = st.chat_input("Ask about compliance, regulations, or policies...")
    
    if user_query:
        if st.session_state.rag_pipeline:
            # Add user message
            st.session_state.messages.append({"role": "user", "content": user_query})
            
            # Get AI response
            with st.spinner("🔍 Analyzing compliance documents..."):
                try:
                    response = st.session_state.rag_pipeline.query(
                        user_query,
                        show_citations=st.session_state.show_citations
                    )
                    
                    # Save to history
                    save_history(user_query, response["answer"], response)
                    
                    # Add AI message
                    timestamp = datetime.now().isoformat()
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": response["answer"],
                        "citations": response.get("citations", []),
                        "followups": response.get("followups", []),
                        "question": user_query,
                        "timestamp": timestamp
                    })
                    
                    st.rerun()
                except Exception as e:
                    st.error(f"Error processing query: {e}")
        else:
            st.error("RAG pipeline not initialized. Please check your configuration.")

elif page == "📊 History":
    st.markdown("# 📊 Query History")
    
    history = load_history()
    
    if history:
        # Reverse to show most recent first
        for entry in reversed(history):
            with st.expander(
                f"**{entry['question']}** - {entry['timestamp'][:19]}",
                expanded=False
            ):
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Mode", entry.get("mode", "normal"))
                with col2:
                    st.metric("Scope", entry.get("scope", "both"))
                with col3:
                    st.metric("Confidence", f"{entry.get('confidence', 0)*100:.1f}%")
                with col4:
                    st.metric("Citations", entry.get("num_citations", 0))
                st.markdown(f"**Preview:** {entry.get('answer_preview', 'N/A')}")
    else:
        st.info("No query history yet. Start chatting to build your history!")

elif page == "📚 Resources":
    st.markdown("# 📚 Collected Resources")
    
    st.markdown("""
    <div class='stat-card'>
        <h3>Knowledge Base Overview</h3>
        <p>This section displays all ingested documents and their metadata.</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Document list (placeholder)
    docs = [
        {"name": "RBI Circular 2025", "type": "External", "pages": 45, "status": "Active"},
        {"name": "Internal Loan Policy v2.3", "type": "Internal", "pages": 23, "status": "Active"},
    ]
    
    for doc in docs:
        with st.expander(f"📄 {doc['name']} - {doc['type']}"):
            col1, col2, col3 = st.columns(3)
            with col1:
                st.write(f"**Type:** {doc['type']}")
            with col2:
                st.write(f"**Pages:** {doc['pages']}")
            with col3:
                st.write(f"**Status:** {doc['status']}")

elif page == "⚙️ Settings":
    st.markdown("# ⚙️ Settings")
    
    st.markdown("### Backend Configuration")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### LLM Configuration")
        enable_llm = st.checkbox("Enable LLM", value=ENABLE_LLM, help="Use Ollama LLM for answer synthesis")
        enable_rerank = st.checkbox("Enable LLM Reranking", value=ENABLE_LLM_RERANK, help="Use LLM to rerank retrieved documents")
    
    with col2:
        st.markdown("#### Search Configuration")
        enable_fuzzy = st.checkbox("Enable Fuzzy Search", value=ENABLE_FUZZY, help="Use fuzzy matching for better recall")
    
    st.markdown("---")
    st.markdown("### System Information")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.info(f"**Pipeline Status:** {'✅ Initialized' if st.session_state.initialized else '❌ Not Initialized'}")
    with col2:
        db_exists = os.path.exists("./db")
        st.info(f"**Database:** {'✅ Found' if db_exists else '❌ Not Found'}")
    with col3:
        try:
            if st.session_state.rag_pipeline and st.session_state.rag_pipeline.llm:
                st.info("**LLM:** ✅ Connected")
            else:
                st.warning("**LLM:** ❌ Not Connected")
        except:
            st.warning("**LLM:** ❌ Not Connected")
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔄 Reinitialize Pipeline", use_container_width=True):
            st.session_state.rag_pipeline = None
            st.session_state.force_reinit = True
            init_rag_pipeline()
            st.success("✅ Pipeline reinitialized! Database reloaded.")
            st.rerun()
    with col2:
        if st.button("🔄 Refresh Knowledge Base", use_container_width=True):
            st.session_state.rag_pipeline = None
            st.session_state.force_reinit = True
            st.info("💡 Refreshing... The app will reload with the latest database.")
            st.rerun()

