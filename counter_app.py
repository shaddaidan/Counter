import streamlit as st
import pandas as pd
from datetime import datetime
import os

# ----------------------
# Configuration
# ----------------------
COUNTERS_CONFIG = {
    "answered_calls": {"label": "Answered Calls", "icon": "📞", "color": "#2ecc71"},
    "conversations": {"label": "Conversations", "icon": "💬", "color": "#3498db"},
    "voicemails": {"label": "Voicemails", "icon": "📧", "color": "#f39c12"},
    "no_answers": {"label": "No Answers", "icon": "📵", "color": "#95a5a6"},
    "hangups": {"label": "Hang-ups", "icon": "📴", "color": "#e74c3c"},
    "appointments": {"label": "Appointments", "icon": "📅", "color": "#9b59b6"}
}

# ----------------------
# Excel Functions
# ----------------------
def get_user_filename(username):
    """Generate filename based on username"""
    return f"call_tracker_{username.lower().replace(' ', '_')}.xlsx"

def save_to_excel(username="default"):
    """Save current data to user-specific Excel file"""
    filename = get_user_filename(username)
    
    # Calculate total calls (all interactions except appointments)
    total_calls = (st.session_state.answered_calls + st.session_state.conversations + 
                   st.session_state.voicemails + st.session_state.no_answers + 
                   st.session_state.hangups)
    
    # Calculate conversion rate
    conversion_rate = (st.session_state.appointments / total_calls * 100) if total_calls > 0 else 0
    
    # Prepare data
    data = {
        'Date': [datetime.now().strftime("%Y-%m-%d")],
        'Time': [datetime.now().strftime("%H:%M:%S")],
        'Answered Calls': [st.session_state.answered_calls],
        'Conversations': [st.session_state.conversations],
        'Voicemails Left': [st.session_state.voicemails],
        'No Answers': [st.session_state.no_answers],
        'Hang-ups': [st.session_state.hangups],
        'Appointments Booked': [st.session_state.appointments],
        'Total Calls': [total_calls],
        'Conversion Rate (%)': [round(conversion_rate, 2)]
    }
    
    new_df = pd.DataFrame(data)
    
    # Check if file exists and append data
    if os.path.exists(filename):
        try:
            existing_df = pd.read_excel(filename)
            combined_df = pd.concat([existing_df, new_df], ignore_index=True)
        except Exception:
            combined_df = new_df
    else:
        combined_df = new_df
    
    # Save to Excel
    combined_df.to_excel(filename, index=False)
    return filename, len(combined_df)

def load_excel_data(username="default"):
    """Load and return Excel data for display"""
    filename = get_user_filename(username)
    if os.path.exists(filename):
        try:
            df = pd.read_excel(filename)
            return df
        except Exception as e:
            return None
    return None

def reset_excel_data(username="default"):
    """Reset (delete) the Excel file for a user"""
    filename = get_user_filename(username)
    if os.path.exists(filename):
        os.remove(filename)
        return True
    return False

# ----------------------
# UI Components
# ----------------------
def create_counter_card(key, config):
    """Create a compact counter card"""
    label = config["label"]
    icon = config["icon"]
    color = config["color"]
    
    with st.container():
        st.markdown(f"""
        <div class="counter-card" style="border-left: 3px solid {color};">
            <div class="counter-header">
                <span class="counter-icon">{icon}</span>
                <span class="counter-label">{label}</span>
            </div>
            <div class="counter-value">{st.session_state[key]}</div>
        </div>
        """, unsafe_allow_html=True)
        
        # Button controls
        col1, col2, col3 = st.columns([1, 2, 1], gap="small")
        with col1:
            st.markdown('<div class="decrease-btn">', unsafe_allow_html=True)
            if st.button("－", key=f"{key}_dec", help=f"Decrease {label}"):
                st.session_state[key] = max(0, st.session_state[key] - 1)
                st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col3:
            st.markdown('<div class="increase-btn">', unsafe_allow_html=True)
            if st.button("＋", key=f"{key}_inc", help=f"Increase {label}"):
                st.session_state[key] += 1
                # Auto-increment conversations when appointments are added
                if key == "appointments":
                    st.session_state["conversations"] += 1
                st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)

def create_summary_stats():
    """Create summary statistics section"""
    # Total calls = sum of all interactions except appointments
    total_calls = (st.session_state.answered_calls + st.session_state.conversations + 
                  st.session_state.voicemails + st.session_state.no_answers + 
                  st.session_state.hangups)
    conversion_rate = (st.session_state.appointments / total_calls * 100) if total_calls > 0 else 0
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Calls", total_calls)
    with col2:
        st.metric("Appointments", st.session_state.appointments)
    with col3:
        st.metric("Conversion Rate", f"{conversion_rate:.1f}%")

# ----------------------
# Streamlit App Setup
# ----------------------
st.set_page_config(
    page_title="📞 Call Tracker",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS
st.markdown("""
<style>
    /* Main container */
    .main > div {
        padding-top: 1rem;
        padding-bottom: 1rem;
    }
    
    /* Header styling */
    .main-header {
        text-align: center;
        margin-bottom: 1rem;
        padding: 0.8rem;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 8px;
        color: white;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
    }
    
    .main-header h1 {
        margin: 0;
        font-size: 1.4rem;
        font-weight: 700;
    }
    
    /* Counter cards */
    .counter-card {
        background: white;
        padding: 0.6rem;
        border-radius: 6px;
        margin-bottom: 0.5rem;
        box-shadow: 0 1px 4px rgba(0,0,0,0.08);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
        border-left: 3px solid #3498db;
    }
    
    .counter-card:hover {
        transform: translateY(-1px);
        box-shadow: 0 2px 6px rgba(0,0,0,0.12);
    }
    
    .counter-header {
        display: flex;
        align-items: center;
        margin-bottom: 0.3rem;
    }
    
    .counter-icon {
        font-size: 0.9rem;
        margin-right: 0.4rem;
    }
    
    .counter-label {
        font-size: 0.75rem;
        font-weight: 600;
        color: #2c3e50;
    }
    
    .counter-value {
        font-size: 1.2rem;
        font-weight: bold;
        color: #2c3e50;
        text-align: center;
        margin: 0.3rem 0;
    }
    
    /* Button styling */
    .stButton > button {
        width: 100%;
        border-radius: 6px;
        border: none;
        font-weight: bold;
        transition: all 0.2s ease;
        height: 2rem;
        font-size: 1rem;
    }
    
    .stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 2px 6px rgba(0,0,0,0.2);
    }
    
    /* Decrease button (red) */
    .decrease-btn button {
        background-color: #e74c3c !important;
        color: white !important;
    }
    
    .decrease-btn button:hover {
        background-color: #c0392b !important;
    }
    
    .increase-btn .stButton > button {
        background-color: #27ae60 !important;
        color: white !important;
        font-size: 1.2rem !important;
        font-weight: bold !important;
        border-radius: 8px !important;
        padding: 0.4rem 1rem !important;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.2) !important;
        transition: all 0.2s ease-in-out !important;
    }

    .increase-btn .stButton > button:hover {
        background-color: #229954 !important;
        transform: scale(1.05) !important;
    }
    
    /* Export section */
    .export-section {
        background: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        margin-top: 0.8rem;
        text-align: center;
        border: 2px dashed #dee2e6;
    }
    
    /* Metrics styling */
    .metric-container {
        background: white;
        padding: 0.8rem;
        border-radius: 6px;
        text-align: center;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }
    
    /* Remove Streamlit default spacing */
    .block-container {
        padding-top: 1rem;
        padding-bottom: 1rem;
    }
    
    /* Hide Streamlit menu and footer */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* User section styling */
    .user-section {
        background: #f1f5f9;
        padding: 1rem;
        border-radius: 8px;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
for key in COUNTERS_CONFIG:
    if key not in st.session_state:
        st.session_state[key] = 0

if 'show_data' not in st.session_state:
    st.session_state.show_data = False

if 'username' not in st.session_state:
    st.session_state.username = "default"

# ----------------------
# User Section
# ----------------------
with st.container():
    st.markdown('<div class="user-section">', unsafe_allow_html=True)
    st.subheader("👤 User Settings")
    
    username = st.text_input("Enter your name to create or load your personal tracking sheet:", 
                           value=st.session_state.username,
                           key="username_input")
    
    if st.button("Set User", help="Save your name and load your personal tracking sheet"):
        st.session_state.username = username.strip() or "default"
        st.success(f"User set to: {st.session_state.username}")
        st.rerun()
    
    st.markdown('</div>', unsafe_allow_html=True)

# ----------------------
# Main App Layout
# ----------------------

# Header
st.markdown(f"""
<div class="main-header">
    <h1>📞 Call Tracker Dashboard - {st.session_state.username}</h1>
    <p style="margin: 0.3rem 0 0 0; opacity: 0.9; font-size: 0.8rem;">Track your daily call activities efficiently</p>
</div>
""", unsafe_allow_html=True)

# Summary Stats
st.subheader("📊 Quick Stats", help="Total calls = sum of all interactions except appointments")
create_summary_stats()

st.subheader("📋 Call Counters")

# Counter Grid - 3 columns for more compact layout
col1, col2, col3 = st.columns(3, gap="small")

counter_items = list(COUNTERS_CONFIG.items())
for i, (key, config) in enumerate(counter_items):
    if i % 3 == 0:
        with col1:
            create_counter_card(key, config)
    elif i % 3 == 1:
        with col2:
            create_counter_card(key, config)
    else:
        with col3:
            create_counter_card(key, config)

# Save & View Section
st.markdown("---")
st.subheader("💾 Save & View Data")

col1, col2, col3, col4 = st.columns([1, 1, 1, 1])

with col1:
    if st.button("💾 Save to Excel", type="primary", use_container_width=True):
        try:
            filename, total_records = save_to_excel(st.session_state.username)
            st.success(f"✅ Data saved to {filename}! Total records: {total_records}")
        except Exception as e:
            st.error(f"❌ Save failed: {str(e)}")

with col2:
    if st.button("🔄 Reset Counters", help="Reset all counters to zero"):
        for key in COUNTERS_CONFIG:
            st.session_state[key] = 0
        st.rerun()

with col3:
    if st.button("🗑️ Reset Excel Data", help="Delete all saved data for current user"):
        if reset_excel_data(st.session_state.username):
            st.success("Excel data reset successfully!")
        else:
            st.info("No Excel file found for this user")

with col4:
    if st.button("📊 View Data", help="View saved Excel data"):
        st.session_state.show_data = not st.session_state.get('show_data', False)
        st.rerun()

# Display Excel data if requested
if st.session_state.get('show_data', False):
    st.subheader("📈 Saved Data")
    df = load_excel_data(st.session_state.username)
    if df is not None and not df.empty:
        # Show summary stats
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Sessions", len(df))
        with col2:
            st.metric("Avg Conversion Rate", f"{df['Conversion Rate (%)'].mean():.1f}%")
        with col3:
            st.metric("Total Appointments", df['Appointments Booked'].sum())
        with col4:
            st.metric("Total Calls Made", df['Total Calls'].sum())
        
        # Show recent data (last 10 records)
        st.write("**Recent Sessions (Last 10):**")
        recent_df = df.tail(10).copy()
        recent_df = recent_df.sort_values(['Date', 'Time'], ascending=False)
        st.dataframe(recent_df, use_container_width=True, hide_index=True)
        
        # Download button for full data
        st.download_button(
            label="📥 Download Full Excel File",
            data=df.to_csv(index=False).encode('utf-8'),
            file_name=f"call_tracker_{st.session_state.username}_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )
    else:
        st.info("No data saved yet. Start tracking and save your first session!")

# Info section
with st.expander("ℹ️ How to Use"):
    st.markdown("""
    **Quick Guide:**
    - **Set your name** to create/load your personal tracking sheet
    - Use **+** (green) and **−** (red) buttons to track your call activities
    - Monitor your **conversion rate** in the Quick Stats section
    - **Save to Excel** to store your data locally in an Excel file
    - **View Data** to see your saved sessions and performance metrics
    - **Reset Counters** to zero out all counters
    - **Reset Excel Data** to delete all saved data for current user
    - **Download** your complete data history as needed
    
    **Excel Files:** Each user gets their own file named `call_tracker_[username].xlsx`
    
    **Tip:** The dashboard updates in real-time as you make changes!
    """)