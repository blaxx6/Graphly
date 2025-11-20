import os
import pandas as pd
import streamlit as st
import time
import seaborn as sns
import nlu_core
import generation_engine
import baseline_generator
import validator
import google.generativeai as genai


# --- 1. CONSTANTS & SETUP ---


# Define temporary file paths
TEMP_DATA_FILE = "temp_data.csv"
TEMP_CHART_FILE = "temp_chart.png"


# --- 2. STYLING & THEME ---


def load_css():
    """
    Loads the unified, professional CSS theme for the entire application,
    with a more futuristic body, animated header accent, and glowing footer.
    """
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    
    /* --- Base Font & Colors --- */
    html, body, [class*="st-"], [class*="View-"] {
        font-family: 'Inter', sans-serif;
        color: #E0E0E0;
    }

    /* --- Main App Background (subtle futuristic grid + glows) --- */
    [data-testid="stAppViewContainer"] {
        background:
            radial-gradient(circle at 0% 0%, rgba(0, 229, 229, 0.08), transparent 55%),
            radial-gradient(circle at 100% 100%, rgba(0, 229, 229, 0.06), transparent 55%),
            #05050B;
        background-attachment: fixed;
        position: relative;
        overflow: hidden;
    }

    /* Light grid overlay for a sci‑fi feel (kept subtle for performance/clarity) */
    [data-testid="stAppViewContainer"]::before {
        content: "";
        position: fixed;
        inset: 0;
        pointer-events: none;
        background-image:
            linear-gradient(rgba(255, 255, 255, 0.03) 1px, transparent 1px),
            linear-gradient(90deg, rgba(255, 255, 255, 0.02) 1px, transparent 1px);
        background-size: 0 0, 0 0; /* default off; bump sizes if you want visible grid */
        opacity: 0.25;
        mix-blend-mode: soft-light;
    }

    /* --- Make Columns into "Cards" --- */
    [data-testid="stHorizontalBlock"] > [data-testid="stVerticalBlock"] { 
        background-color: #1A1A2A; 
        border-radius: 12px;
        padding: 1.5rem 1.75rem;
        border: 1px solid #00E5E5; 
        box-shadow: 0 0 15px rgba(0, 229, 229, 0.1); 
    }
    
    /* --- Typography --- */
    h1 { 
        font-weight: 700; 
        color: #FFFFFF; 
        padding-top: 1rem;
    }
    
    h1 + [data-testid="stMarkdown"] p {
        font-size: 1.15rem;
        color: #999;
        margin-bottom: 2rem;
    }

    h2 { 
        font-weight: 600; 
        color: #F0F0E0;
        border-bottom: 2px solid #333; 
        padding-bottom: 8px;
        margin-top: 1rem; 
    }
    h3 { 
        font-weight: 600; 
        color: #00E5E5;
    }

    [data-testid="stVerticalBlock"] [data-testid="stMarkdown"] p,
    [data-testid="stVerticalBlock"] [data-testid="stMarkdown"] li {
        font-size: 1.05rem;
        line-height: 1.6;
    }

    /* --- Consistent Buttons --- */
    [data-testid="stButton"] button {
        background-color: #00E5E5; 
        color: #0A0A10; 
        border-radius: 8px;
        border: none;
        padding: 12px 18px; 
        font-weight: 700; 
        font-family: 'Inter', sans-serif; 
        text-transform: uppercase; 
        letter-spacing: 0.5px; 
        transition: all 0.2s ease;
        box-shadow: 0 0 10px rgba(0, 229, 229, 0.3);
        cursor: pointer;
    }
    [data-testid="stButton"] button:hover {
        background-color: #00F5F5; 
        box-shadow: 0 0 20px rgba(0, 229, 229, 0.7); 
        transform: scale(1.02);
    }
    [data-testid="stButton"] button:focus-visible {
        outline: 2px solid #00F5F5;
        outline-offset: 2px;
        box-shadow: 0 0 20px rgba(0, 229, 229, 0.7);
    }
    [data-testid="stButton"] button:disabled {
        background-color: #222;
        color: #555;
        box-shadow: none;
        border: 1px solid #333;
        cursor: not-allowed;
    }

    /* --- Consistent Tabs --- */
    [data-testid="stTabs"] [role="tablist"] { 
        background-color: #0A0A10;
        border-radius: 8px;
        padding: 4px;
    }
    [data-testid="stTab"] {
        font-weight: 500;
        color: #777; 
        border-radius: 6px;
        padding: 10px 14px;
        border: none;
    }
    [data-testid="stTab"][aria-selected="true"] {
        background-color: #1A1A2A; 
        color: #00E5E5; 
        box-shadow: 0 2px 8px -2px rgba(0, 229, 229, 0.5);
    }

    /* --- Consistent Inputs & Uploaders --- */
    [data-testid="stTextInput"] input, 
    [data-testid="stSelectbox"] div[data-baseweb="select"] {
        border-radius: 8px;
        border: 1px solid #333;
        background-color: #0A0A10;
        color: #E0E0E0;
    }
    [data-testid="stTextInput"] input:focus,
    [data-testid="stSelectbox"] div[data-baseweb="select"]:focus {
        border-color: #00E5E5; 
        box-shadow: 0 0 0 2px rgba(0, 229, 229, 0.5);
    }
    
    [data-testid="stFileUploader"] {
        border-radius: 8px;
        border: 1px dashed #00E5E5;
        background-color: #1A1A2A;
    }
    [data-testid="stFileUploader"] label {
        color: #00E5E5; 
    }
    [data-testid="stFileUploader"] div[data-testid="stText"] {
        color: #E0E0E0 !important;
        font-weight: 500;
    }

    /* --- Hide Default Streamlit Header --- */
    [data-testid="stHeader"] {
        background: none;
        visibility: hidden;
    }

    /* --- Futuristic Fixed Header with Motion --- */
    .app-header {
        position: fixed;
        top: 0;
        left: 0;
        right: 0;
        height: 58px;
        background: linear-gradient(90deg, #080814 0%, #101827 50%, #080814 100%);
        border-bottom: 1px solid rgba(0, 229, 229, 0.35);
        display: flex;
        align-items: center;
        padding: 0 2rem;
        z-index: 1000;
        box-shadow: 0 10px 40px rgba(0, 0, 0, 0.6);
        overflow: hidden;
    }

    /* Sweeping neon line across header */
    .app-header::before {
        content: "";
        position: absolute;
        inset: -2px;
        background: linear-gradient(
            120deg,
            transparent 0%,
            rgba(0, 229, 229, 0.4) 50%,
            transparent 100%
        );
        mix-blend-mode: screen;
        opacity: 0.0;
        transform: translateX(-60%);
        animation: headerSweep 5.5s ease-in-out infinite;
        pointer-events: none;
    }

    @keyframes headerSweep {
        0% {
            transform: translateX(-80%);
            opacity: 0;
        }
        20% {
            opacity: 0.55;
        }
        45% {
            transform: translateX(40%);
            opacity: 0.9;
        }
        70% {
            transform: translateX(90%);
            opacity: 0.2;
        }
        100% {
            transform: translateX(140%);
            opacity: 0;
        }
    }

    .header-left {
        position: relative;
        display: flex;
        align-items: center;
        gap: 0.75rem;
    }

    /* Small pulsing orb next to title */
    .header-orb {
        width: 12px;
        height: 12px;
        border-radius: 999px;
        background: radial-gradient(circle, #00F5F5 0%, #00E5E5 40%, #021619 100%);
        box-shadow:
            0 0 12px rgba(0, 229, 229, 0.9),
            0 0 30px rgba(0, 229, 229, 0.5);
        animation: orbPulse 2.8s ease-in-out infinite;
    }

    @keyframes orbPulse {
        0%, 100% {
            transform: scale(1);
            box-shadow:
                0 0 8px rgba(0, 229, 229, 0.7),
                0 0 16px rgba(0, 229, 229, 0.3);
        }
        50% {
            transform: scale(1.25);
            box-shadow:
                0 0 18px rgba(0, 245, 245, 1),
                0 0 36px rgba(0, 245, 245, 0.8);
        }
    }

    .header-title {
        font-size: 1.25rem;
        font-weight: 600;
        color: #E9FBFB;
        letter-spacing: 0.04em;
        text-shadow: 0 0 10px rgba(0, 229, 229, 0.65);
        white-space: nowrap;
    }

    .header-tag {
        font-size: 0.78rem;
        font-weight: 500;
        color: #8AA0A8;
        padding: 4px 9px;
        border-radius: 999px;
        border: 1px solid rgba(0, 229, 229, 0.4);
        background: radial-gradient(circle at 0 0, rgba(0, 229, 229, 0.25), transparent 55%);
        box-shadow: 0 0 12px rgba(0, 229, 229, 0.15);
    }

    /* Main content padding to avoid overlap with fixed header */
    [data-testid="stAppViewContainer"] > .main {
        padding-top: 80px;
    }

    /* --- Futuristic Footer --- */
    .app-footer {
        position: relative;
        width: 100%;
        background: radial-gradient(circle at 50% 0%, rgba(0, 229, 229, 0.12), #060610 60%);
        border-top: 1px solid rgba(0, 229, 229, 0.35);
        padding: 1.7rem 2rem 1.9rem 2rem;
        margin-top: 3rem;
        text-align: center;
        color: #8C9AA5;
        font-size: 0.9rem;
        letter-spacing: 0.03em;
        box-shadow: 0 -12px 40px rgba(0, 0, 0, 0.7);
        overflow: hidden;
    }

    /* Animated glowing line in footer */
    .app-footer::before {
        content: "";
        position: absolute;
        top: 0;
        left: 10%;
        right: 10%;
        height: 1px;
        background: linear-gradient(
            90deg,
            transparent,
            rgba(0, 229, 229, 0.75),
            transparent
        );
        filter: blur(0.3px);
        opacity: 0.15;
        animation: footerGlow 6s ease-in-out infinite;
        pointer-events: none;
    }

    @keyframes footerGlow {
        0%, 100% {
            opacity: 0.15;
        }
        50% {
            opacity: 0.8;
        }
    }

    .footer-label {
        color: #5D6A78;
        text-transform: uppercase;
        font-size: 0.7rem;
        letter-spacing: 0.22em;
        margin-bottom: 0.35rem;
    }

    .footer-main {
        color: #E0F5F5;
        font-weight: 500;
    }

    .footer-main span {
        color: #00E5E5;
    }

    /* --- Status Boxes & Output --- */
    [data-testid="stSuccess"] {
        border-color: #0D926B;
        background-color: #063C2B;
        color: #17E9A3;
        border-radius: 8px;
    }
    [data-testid="stError"] {
        border-color: #DA3E51;
        background-color: #4B1A21;
        color: #FFB3BC;
        border-radius: 8px;
    }
    
    [data-testid="stJson"] {
        background-color: #1A1A2A;
        border: 1px solid #00E5E5;
        box-shadow: 0 0 10px rgba(0, 229, 229, 0.1);
        border-radius: 8px;
        padding: 1rem;
    }
    
    [data-testid="stImage"] img {
        background-color: white;
        border-radius: 8px;
    }

    /* --- Consistent Expander Styling --- */
    [data-testid="stExpander"] {
        border-radius: 8px;
        border: 1px solid #333; 
        background: none; 
    }
    
    [data-testid="stExpander"] summary {
        font-family: 'Inter', sans-serif !important; 
        font-weight: 600;
        color: #00E5E5; 
        border-radius: 8px; 
        background-color: #1A1A2A; 
    }
    [data-testid="stExpander"] summary:hover {
        color: #00F5F5; 
    }

    [data-testid="stExpander"] summary span {
        font-family: 'Inter', sans-serif !important;
    }
    
    /* Hide the default Streamlit expander arrow */
    [data-testid="stExpander"] summary [data-testid="stIconMaterial"] {
        display: none !important;
    }
    
    /* Re-align text after removing icon */
    [data-testid="stExpander"] summary > div:first-child {
        padding-left: 0.5rem !important; 
    }
    
    [data-testid="stExpander"] [data-testid="stVerticalBlock"] { 
        background-color: #0A0A10; 
        padding-top: 1rem; 
    }
    
    [data-testid="stExpander"] [data-testid="stDataFrame"] {
        background-color: #0A0A10;
    }
    [data-testid="stExpander"] [data-testid="stDataFrame"] .col-header {
        background-color: #1A1A2A !important;
        color: #00E5E5;
        font-weight: 600;
    }
    [data-testid="stExpander"] [data-testid="stDataFrame"] .cell {
        background-color: #1A1A2A;
        color: #E0E0E0;
        border-color: #333;
    }
    </style>
    """, unsafe_allow_html=True)


def render_header():
    """Renders the subtle yet futuristic fixed header with motion."""
    st.markdown("""
    <div class="app-header">
        <div class="header-left">
            <span class="header-orb"></span>
            <span class="header-title"> Graphly. </span>
            <span class="header-tag">Hybrid · Manual · Baseline</span>
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_footer():
    """Renders a futuristic footer that matches the header and body theme."""
    st.markdown("""
    <div class="app-footer">
        <div class="footer-label">INFRA · STATUS</div>
        <div class="footer-main">Powered by <span>Streamlit</span> &amp; <span>Google Gemini</span></div>
    </div>
    """, unsafe_allow_html=True)


# --- 3. CORE LOGIC & HELPER FUNCTIONS ---


def run_generation(chart_details: dict, engine_name: str, code_to_show: str):
    """
    Helper function to securely validate and execute generated plot code.
    This version uses the robust logic from 'app.py' to:
    1. Use the in-memory st.session_state.df instead of re-reading from disk.
    2. Explicitly save the plot to a file (TEMP_CHART_FILE).
    3. Explicitly clear the matplotlib figure (plt.clf()) to prevent plots
       from bleeding into each other on subsequent runs.
    """
    try:
        st.subheader(f"📊 {engine_name} Output")
        
        st.markdown("**Step 1:** Generating templated code...")
        
        # 1. Modify code to use the in-memory dataframe, not the temp file
        hybrid_code_exec = code_to_show.replace(
            f"df = pd.read_csv('{TEMP_DATA_FILE}')", 
            "pass # df already in scope"
        )
        
        # 2. Force code to save the plot and clear the figure
        save_and_clear_code = f"""
import matplotlib.pyplot as plt
plt.savefig('{TEMP_CHART_FILE}')
plt.clf()
"""
        hybrid_code_exec += f"\n{save_and_clear_code}\n"
        
        # Step 3: AST Validator
        st.markdown("**Step 2:** Validating code safety (AST Check)...")
        is_safe, violations = validator.validate_code(hybrid_code_exec)
        if not is_safe:
            st.error(f"Code validation failed: {violations}")
            return
        
        st.success("✅ Code is safe.")
        
        # Step 4: Secure Execution
        st.markdown("**Step 3:** Executing code...")
        exec_globals = {
            "pd": pd,
            "plt": __import__("matplotlib.pyplot"),
            "sns": __import__("seaborn"),
            "df": st.session_state.df  # Pass the dataframe from session state
        }
        
        exec(hybrid_code_exec, exec_globals)
        
        # Step 5: Display Results
        st.image(TEMP_CHART_FILE, caption="Generated Plot")
        
        # Clean up the temp chart file
        if os.path.exists(TEMP_CHART_FILE):
            os.remove(TEMP_CHART_FILE)
            
        with st.expander("Show Generated Code"):
            st.code(code_to_show, language="python")  # Show original code

    except Exception as e:
        st.error(f"An error occurred: {e}")
        st.error("--- DEBUG: Code that failed ---")
        st.code(hybrid_code_exec, language="python")  # Show failed exec code


# --- 4. SESSION STATE INITIALIZATION ---


if 'df' not in st.session_state:
    st.session_state.df = None
if 'df_columns' not in st.session_state:
    st.session_state.df_columns = []


# --- 5. MAIN APP UI & LAYOUT ---


st.set_page_config(page_title="Graph Generator", layout="wide", page_icon="📈")
load_css()
render_header()

# --- v FIXED v ---
# This line now checks for secrets.toml *or* the environment variable
# This was the fix from our previous conversation.
API_KEY = st.secrets.get("GOOGLE_API_KEY") or os.environ.get("GOOGLE_API_KEY")

if not API_KEY:
    st.error("🚨 Error: GOOGLE_API_KEY not found. Please add it to your Streamlit secrets.")
    st.info(
        "Create a file named .streamlit/secrets.toml and add:\n"
        '[secrets]\nGOOGLE_API_KEY = "YOUR_API_KEY_HERE"\n\n'
        "Or, run the app with:\n"
        'GOOGLE_API_KEY="YOUR_KEY" streamlit run app.py'
    )
    st.stop()
# --- ^ FIXED ^ ---


st.title("Graph Generator")
st.markdown(
    "Generate data visualizations instantly in two steps: "
    "**(1)** load your dataset, **(2)** configure how you want the chart."
)

# --- STEP 1 · LOAD DATA (full‑width section) ---

st.markdown("### 1 · Load data")

load_left, load_right = st.columns([1.3, 1.7], vertical_alignment="top")

with load_left:
    st.subheader("Data source")

    # Option 1: File Upload
    st.markdown("Upload a `.csv` or `.xlsx` file to work with your own dataset.")
    uploaded_file = st.file_uploader("Upload file", type=["csv", "xlsx"])

    if uploaded_file:
        try:
            if uploaded_file.name.endswith(".csv"):
                df = pd.read_csv(uploaded_file)
            else:
                df = pd.read_excel(uploaded_file)

            # Persist to temp for baseline engine
            df.to_csv(TEMP_DATA_FILE, index=False)

            # Store in session state
            st.session_state.df = df
            st.session_state.df_columns = df.columns.tolist()

            st.success("File uploaded successfully!")
        except Exception as e:
            st.error(f"Error loading data: {e}")
            st.session_state.df = None
            st.session_state.df_columns = []

    # Option 2: Sample Data
    st.markdown("Or quickly try the app with a built‑in sample dataset.")
    if st.button("Load sample 'tips' dataset", use_container_width=True):
        df = sns.load_dataset("tips")
        df.to_csv(TEMP_DATA_FILE, index=False)

        st.session_state.df = df
        st.session_state.df_columns = df.columns.tolist()

        st.success("Sample 'tips' dataset loaded!")

with load_right:
    st.subheader("Dataset overview")

    if st.session_state.df is None:
        st.info(
            "No dataset loaded yet. Upload a file on the left or use the sample dataset "
            "to unlock chart creation."
        )
    else:
        df = st.session_state.df
        rows, cols = df.shape

        # Compact stats card
        stat_cols = st.columns(3)
        with stat_cols[0]:
            st.metric("Rows", f"{rows:,}")
        with stat_cols[1]:
            st.metric("Columns", f"{cols}")
        with stat_cols[2]:
            st.metric("Previewed", "Head(5)")

        with st.expander("Show data preview", expanded=True):
            st.dataframe(df.head(), use_container_width=True)

        with st.expander("Show column names"):
            st.write(st.session_state.df_columns)

st.markdown("---")

# --- STEP 2 · CREATE PLOT (full‑width section) ---

st.markdown("### 2 · Create plot")

if st.session_state.df is None:
    st.warning("Load a dataset in step 1 to enable chart configuration.")
else:
    tab1, tab2, tab3 = st.tabs(
        ["🦾 AI Generator (Hybrid)", "⛮ Manual controls", "🙆🏾 AI Generator (Baseline)"]
    )

    # --- TAB 1: HYBRID AI ENGINE ---
    with tab1:
        st.subheader("Generate with natural language")

        with st.form("hybrid_form", clear_on_submit=False):
            user_prompt = st.text_input(
                "Describe the chart you want "
                "(e.g., 'histogram of total_bill by day, colored by sex')"
            )

            # --- v FIXED v ---
            # Removed 'or not user_prompt' from the disabled check
            generate_hybrid = st.form_submit_button(
                "Generate with hybrid engine",
                disabled=(st.session_state.df is None),
            )
            # --- ^ FIXED ^ ---

        if generate_hybrid:
            with st.spinner("Generating with hybrid engine..."):
                try:
                    st.markdown("**Step 1:** Calling NLU core...")
                    chart_details = nlu_core.get_json_from_prompt(
                        user_prompt, st.session_state.df_columns, API_KEY
                    )
                    st.json(chart_details)

                    st.markdown("**Step 2:** Creating chart code from JSON...")
                    hybrid_code = generation_engine.generate_code_from_json(
                        chart_details, TEMP_DATA_FILE, TEMP_CHART_FILE
                    )

                    run_generation(chart_details, "Hybrid engine", hybrid_code)

                except Exception as e:
                    st.error(f"An error occurred in NLU: {e}")

    # --- TAB 2: MANUAL CONTROLS ---
    with tab2:
        st.subheader("Build your chart manually")

        with st.form("manual_form", clear_on_submit=False):
            chart_types = [
                "bar",
                "line",
                "scatter",
                "pie",
                "histogram",
                "boxplot",
                "heatmap",
            ]
            columns = st.session_state.df_columns

            top_row = st.columns([1.2, 1.8])
            with top_row[0]:
                chart_type = st.selectbox("Chart type", chart_types)
            with top_row[1]:
                title = st.text_input(
                    "Chart title",
                    value=f"My {chart_type.title()} chart",
                )

            x_axis = None
            y_axis = None

            if chart_type in ["bar", "line", "scatter", "pie", "boxplot"]:
                st.markdown("This chart uses both an X and Y axis.")
                axis_cols = st.columns(2)
                with axis_cols[0]:
                    x_axis = st.selectbox(
                        "X‑axis (categorical/labels)", columns, key="manual_x_xy"
                    )
                with axis_cols[1]:
                    y_axis = st.selectbox(
                        "Y‑axis (numerical/values)", columns, key="manual_y_xy"
                    )
            elif chart_type in ["histogram"]:
                st.markdown("This chart uses a single numerical X axis.")
                x_axis = st.selectbox(
                    "X‑axis (numerical)", columns, key="manual_x_hist"
                )
            elif chart_type in ["heatmap"]:
                st.markdown(
                    "Heatmap uses all numerical columns; no explicit axis selection needed."
                )

            generate_manual = st.form_submit_button(
                "Generate manually",
                disabled=(st.session_state.df is None),
            )

        if generate_manual:
            chart_details = {
                "chart_type": chart_type,
                "x_axis": x_axis,
                "y_axis": y_axis,
                "title": title,
            }

            manual_code = generation_engine.generate_code_from_json(
                chart_details, TEMP_DATA_FILE, TEMP_CHART_FILE
            )

            run_generation(chart_details, "Manual", manual_code)

    # --- TAB 3: BASELINE AI ENGINE ---
    with tab3:
        st.subheader("Generate with baseline AI")
        st.markdown(
            "This engine asks the model to write all plotting code from scratch for comparison."
        )

        with st.form("baseline_form", clear_on_submit=False):
            baseline_prompt = st.text_input(
                "Describe the chart you want the baseline engine to create",
                key="baseline_prompt",
            )

            # --- v FIXED v ---
            # Removed 'or not baseline_prompt' from the disabled check
            generate_baseline = st.form_submit_button(
                "Generate with baseline engine",
                disabled=(st.session_state.df is None),
            )
            # --- ^ FIXED ^ ---

        if generate_baseline:
            with st.spinner("Generating with baseline engine..."):
                try:
                    df_sample = st.session_state.df.head().to_string()

                    st.markdown("**Step 1:** Calling baseline LLM for full code...")
                    
                    # This is the fix for the Baseline Engine bug
                    baseline_code = baseline_generator.generate_code_baseline(
                        baseline_prompt,
                        df_sample,
                        TEMP_DATA_FILE,
                        TEMP_CHART_FILE,
                        API_KEY  # Pass the key
                    )

                    st.markdown("**Step 2:** Validating code safety (AST check)...")
                    is_safe, violations = validator.validate_code(baseline_code)
                    if not is_safe:
                        st.error(f"Code validation failed: {violations}")
                    else:
                        st.success("✅ Code is safe.")

                        st.markdown("**Step 3:** Executing code...")
                        exec_globals = {
                            "pd": pd,
                            "plt": __import__("matplotlib.pyplot"),
                            "sns": __import__("seaborn"),
                            "df": st.session_state.df,
                        }

                        baseline_code_exec = baseline_code.replace(
                            f"df = pd.read_csv('{TEMP_DATA_FILE}')",
                            "pass # df already in scope",
                        )

                        exec(baseline_code_exec, exec_globals)

                        st.image(TEMP_CHART_FILE, caption="Generated plot")

                        if os.path.exists(TEMP_CHART_FILE):
                            os.remove(TEMP_CHART_FILE)

                        with st.expander("Show generated code"):
                            st.code(baseline_code, language="python")

                except Exception as e:
                    st.error(f"An error occurred: {e}")

# --- 6. RENDER FOOTER ---


render_footer()