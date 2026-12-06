
import streamlit as st
import httpx
import pandas as pd
import altair as alt
from datetime import date

API_URL = "http://127.0.0.1:8000"

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Ask Your Data | Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# BLUE + LIGHT THEME
# ==========================================

st.markdown("""

<style>
/* =====================================
   GLOBAL THEME
===================================== */

.stApp {
    background: #F5F7FC;
    color: #26364B;
    font-family: "Inter", sans-serif;
}

.block-container {
    max-width: 1500px;
    padding: 2rem 2.5rem 3rem;
}

/* HEADINGS */

h1, h2, h3, h4 {
    color: #142D4E !important;
    font-weight: 750 !important;
    letter-spacing: -0.5px;
}

p, label, li {
    color: #475569;
}

/* SIDEBAR */

[data-testid="stSidebar"] {
    background: #EAF0F9;
    border-right: 1px solid #DCE5F0;
}

[data-testid="stSidebar"] h1 {
    color: #17365D !important;
}

[data-testid="stSidebar"] p {
    color: #64748B;
}

/* KPI CARDS */

[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #E1E8F0;
    border-radius: 16px;
    padding: 22px 20px;
    box-shadow: 0 4px 15px rgba(23, 54, 93, 0.06);
    transition: all 0.2s ease;
}

[data-testid="stMetric"]:hover {
    border-color: #A9C7E8;
    box-shadow: 0 7px 20px rgba(23, 54, 93, 0.10);
}

[data-testid="stMetricLabel"] {
    color: #64748B !important;
    font-size: 14px;
    font-weight: 650;
}

[data-testid="stMetricValue"] {
    color: #17365D !important;
    font-size: 27px;
    font-weight: 800;
}

/* BUTTONS */

.stButton > button {
    background: #FFFFFF;
    color: #1D5D96;
    border: 1px solid #C9D8E9;
    border-radius: 10px;
    min-height: 43px;
    font-weight: 650;
    transition: all 0.2s ease;
}

.stButton > button:hover {
    background: #E8F1FB;
    color: #17365D;
    border-color: #2878B5;
}

/* DOWNLOAD BUTTON */

.stDownloadButton > button {
    background: #17365D;
    color: #FFFFFF;
    border: 1px solid #17365D;
    border-radius: 10px;
    font-weight: 650;
    min-height: 43px;
}

.stDownloadButton > button:hover {
    background: #2878B5;
    color: #FFFFFF;
    border-color: #2878B5;
}

/* INPUTS */

.stSelectbox > div > div,
.stDateInput > div > div {
    background: #FFFFFF;
    border-radius: 10px;
}

/* CHART CONTAINERS */

div[data-testid="stVegaLiteChart"] {
    background: #FFFFFF;
    border: 1px solid #E1E8F0;
    border-radius: 15px;
    padding: 12px;
    box-shadow: 0 3px 12px rgba(23, 54, 93, 0.04);
}

/* TABLES */

div[data-testid="stTable"],
div[data-testid="stDataFrame"] {
    background: #FFFFFF;
    border: 1px solid #E1E8F0;
    border-radius: 12px;
    overflow: hidden;
}

/* EXPANDERS */

div[data-testid="stExpander"] {
    background: #FFFFFF;
    border: 1px solid #E1E8F0;
    border-radius: 12px;
}

/* CHAT MESSAGES */

div[data-testid="stChatMessage"] {
    background: #FFFFFF;
    border: 1px solid #E1E8F0;
    border-radius: 14px;
    padding: 15px;
    margin-bottom: 14px;
}

/* CHAT INPUT */

[data-testid="stChatInput"] {
    background: #FFFFFF;
    border: 1px solid #DCE5F0;
    border-radius: 13px;
}

/* DIVIDERS */

hr {
    border-color: #DCE5F0;
    margin-top: 1.5rem;
    margin-bottom: 1.5rem;
}

/* SMALL SECTION LABELS */

.section-label {
    color: #2878B5;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 2px;
}

/* RESPONSIVE LAYOUT */

@media (max-width: 768px) {
    .block-container {
        padding: 1rem;
    }

    [data-testid="stMetric"] {
        padding: 14px;
    }

    [data-testid="stMetricValue"] {
        font-size: 21px;
    }
}

/* AI ASSISTANT HEADER */

.ai-banner {
    background: linear-gradient(120deg, #E5EFFB, #F5F8FD);
    border: 1px solid #D5E3F3;
    border-radius: 16px;
    padding: 24px;
    margin: 12px 0 22px 0;
}

.ai-banner h2 {
    color: #17365D;
    margin-bottom: 8px;
}

.ai-banner p {
    color: #52657C;
    margin-bottom: 0;
}

/* CHAT SECTION */

div[data-testid="stChatMessage"] {
    box-shadow: 0 3px 12px rgba(23, 54, 93, 0.04);
}

/* SUGGESTED QUESTION BUTTONS */

div[data-testid="stButton"] > button {
    text-align: left;
    padding-left: 15px;
}

</style>

""", unsafe_allow_html=True)


# ==========================================
# SESSION STATE
# ==========================================

if "chat_history" not in st.session_state:
    st.session_state["chat_history"] = []

if "pending_question" not in st.session_state:
    st.session_state["pending_question"] = None

if "filtered_export" not in st.session_state:
    st.session_state["filtered_export"] = None


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def format_number(value):
    try:
        return f"{float(value):,.2f}"
    except (TypeError, ValueError):
        return "0.00"


def show_chart(chart):
    st.altair_chart(chart, use_container_width=True)


def make_bar_chart(df, category_col, value_col, title, color):

    df = df.copy()

    df[value_col] = pd.to_numeric(
        df[value_col],
        errors="coerce"
    )

    df = df.dropna(
        subset=[category_col, value_col]
    )

    df = df.sort_values(
        value_col,
        ascending=False
    )

    if df.empty:
        return None

    chart = alt.Chart(df).mark_bar(
        color=color,
        cornerRadiusTopLeft=5,
        cornerRadiusTopRight=5
    ).encode(

        x=alt.X(
            f"{category_col}:N",
            title=None,
            sort=alt.SortField(
                field=value_col,
                order="descending"
            ),
            axis=alt.Axis(labelAngle=0)
        ),

        y=alt.Y(
            f"{value_col}:Q",
            title=title,
            axis=alt.Axis(format=",.0f"),
            scale=alt.Scale(zero=True)
        ),

        tooltip=[
            alt.Tooltip(
                f"{category_col}:N",
                title=category_col.replace("_", " ").title()
            ),
            alt.Tooltip(
                f"{value_col}:Q",
                title=title,
                format=",.2f"
            )
        ]

    )

    labels = alt.Chart(df).mark_text(
        dy=-9,
        fontSize=11,
        fontWeight="bold",
        color="#24476B"
    ).encode(

        x=alt.X(
            f"{category_col}:N",
            sort=alt.SortField(
                field=value_col,
                order="descending"
            )
        ),

        y=alt.Y(
            f"{value_col}:Q",
            scale=alt.Scale(zero=True)
        ),

        text=alt.Text(
            f"{value_col}:Q",
            format=",.0f"
        )

    )

    return (
        chart + labels
    ).properties(
        height=330
    ).configure_axis(
        labelColor="#475569",
        titleColor="#24476B",
        gridColor="#E5EAF0",
        domainColor="#CBD5E1"
    ).configure_view(
        stroke=None
    )


def make_monthly_chart(df):

    df = df.copy()

    df["month"] = pd.to_datetime(
        df["month"],
        errors="coerce"
    )

    df["total_sales"] = pd.to_numeric(
        df["total_sales"],
        errors="coerce"
    )

    df = df.dropna(
        subset=["month", "total_sales"]
    ).sort_values("month")

    if df.empty:
        return None

    return alt.Chart(df).mark_line(
        color="#2878B5",
        strokeWidth=3,
        point=alt.OverlayMarkDef(
            filled=True,
            size=65,
            color="#17365D"
        )
    ).encode(

        x=alt.X(
            "month:T",
            title="Month",
            axis=alt.Axis(
                format="%b %Y",
                labelAngle=-35
            )
        ),

        y=alt.Y(
            "total_sales:Q",
            title="Total Sales",
            axis=alt.Axis(format=",.0f"),
            scale=alt.Scale(zero=True)
        ),

        tooltip=[
            alt.Tooltip(
                "month:T",
                title="Month",
                format="%B %Y"
            ),
            alt.Tooltip(
                "total_sales:Q",
                title="Total Sales",
                format=",.2f"
            )
        ]

    ).properties(
        height=370
    ).configure_axis(
        labelColor="#475569",
        titleColor="#24476B",
        gridColor="#E5EAF0"
    ).configure_view(
        stroke=None
    )


# ==========================================
# APPLICATION HEADER
# ==========================================

st.markdown(
    '<div style="color:#2878B5;font-size:12px;'
    'font-weight:750;letter-spacing:2px;">'
    'AI POWERED ANALYTICS</div>',
    unsafe_allow_html=True
)

header_left, header_right = st.columns([4, 1])

with header_left:

    st.title("📊 Ask Your Data")

    st.write(
        "Explore business performance, discover trends, "
        "and ask questions using natural language."
    )

with header_right:

    st.markdown(
        "<div style='text-align:right;padding-top:22px;'>"
        "<span style='background:#E0EDFA;color:#1D5D96;"
        "padding:8px 13px;border-radius:20px;"
        "font-weight:700;font-size:13px;'>"
        "● SUPERSTORE ANALYTICS</span></div>",
        unsafe_allow_html=True
    )

st.divider()


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.title("📊 Ask Your Data")

    st.caption("Analytics workspace")

    st.divider()

    
    st.markdown("### Navigation")

    st.markdown("""
    <style>
    .nav-link {
    display: block;
    padding: 11px 12px;
    margin: 5px 0;
    border-radius: 9px;
    color: #334155 !important;
    text-decoration: none !important;
    font-weight: 600;
    transition: background 0.2s;
}

.nav-link:hover {
    background: #DCE9F8;
    color: #17365D !important;
}
</style>

<a class="nav-link" href="#business-dashboard">
    📈 Business Dashboard
</a>

<a class="nav-link" href="#ai-data-assistant">
    🤖 AI Data Assistant
</a>

<a class="nav-link" href="#data-exports">
    📥 Data Exports
</a>
""", unsafe_allow_html=True)

    st.divider()

    if st.button(
        "＋ New Chat",
        use_container_width=True
    ):

        st.session_state["chat_history"] = []
        st.session_state["pending_question"] = None
        st.rerun()

    st.divider()

    st.markdown("### About")

    st.caption(
        "AI-powered analytics built using Python, "
        "Streamlit, FastAPI, DuckDB and Ollama."
    )

    st.divider()

    st.caption(
        f"Conversation questions: "
        f"{len(st.session_state['chat_history'])}"
    )


# ==========================================
# DASHBOARD FILTERS
# ==========================================
st.markdown('<div id="business-dashboard"></div>', unsafe_allow_html=True)
try:

    options_response = httpx.get(
        f"{API_URL}/filter-options",
        timeout=30.0
    )

    options_response.raise_for_status()

    options = options_response.json()

    min_date = date.fromisoformat(
        options["min_date"][:10]
    )

    max_date = date.fromisoformat(
        options["max_date"][:10]
    )

    st.markdown(
        '<div style="color:#2878B5;font-size:12px;'
        'font-weight:750;letter-spacing:2px;">'
        'FILTER YOUR DATA</div>',
        unsafe_allow_html=True
    )

    st.subheader("Dashboard Filters")

    filter_col1, filter_col2 = st.columns([2, 1])

    with filter_col1:

        selected_dates = st.date_input(
            "Select Date Range",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date
        )

    with filter_col2:

        selected_category = st.selectbox(
            "Product Category",
            ["All"] + options["categories"]
        )

    if (
        isinstance(selected_dates, (tuple, list))
        and len(selected_dates) == 2
    ):

        start_date, end_date = selected_dates

        response = httpx.get(
            f"{API_URL}/filtered-dashboard",
            params={
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat(),
                "category": selected_category
            },
            timeout=60.0
        )

        response.raise_for_status()

        dashboard = response.json()

        summary = dashboard["summary"]

        st.divider()

        # ======================================
        # KPI CARDS
        # ======================================

        st.markdown(
            '<div style="color:#2878B5;font-size:12px;'
            'font-weight:750;letter-spacing:2px;">'
            'BUSINESS PERFORMANCE</div>',
            unsafe_allow_html=True
        )

        st.subheader("Business Overview")

        kpi1, kpi2, kpi3, kpi4 = st.columns(4)

        kpi1.metric(
            "💰 Total Sales",
            format_number(summary["total_sales"])
        )

        kpi2.metric(
            "📈 Total Profit",
            format_number(summary["total_profit"])
        )

        kpi3.metric(
            "🛒 Total Orders",
            f"{summary['total_orders']:,}"
        )

        kpi4.metric(
            "👥 Total Customers",
            f"{summary['total_customers']:,}"
        )

        st.divider()

        # ======================================
        # CATEGORY AND REGION CHARTS
        # ======================================

        st.markdown(
            '<div style="color:#2878B5;font-size:12px;'
            'font-weight:750;letter-spacing:2px;">'
            'SALES AND PROFIT ANALYSIS</div>',
            unsafe_allow_html=True
        )

        st.subheader("Category & Regional Performance")

        chart_col1, chart_col2 = st.columns(2)

        with chart_col1:

            st.markdown("#### Sales by Category")

            category_df = pd.DataFrame(
                dashboard["category_sales"]
            )

            if not category_df.empty:

                category_chart = make_bar_chart(
                    category_df,
                    "category",
                    "total_sales",
                    "Total Sales",
                    "#2878B5"
                )

                if category_chart is not None:
                    show_chart(category_chart)
                else:
                    st.info("No category sales data available.")

            else:

                st.info("No category sales data available.")

        with chart_col2:

            st.markdown("#### Profit by Region")

            region_df = pd.DataFrame(
                dashboard["regional_profit"]
            )

            if not region_df.empty:

                region_chart = make_bar_chart(
                    region_df,
                    "region",
                    "total_profit",
                    "Total Profit",
                    "#16A085"
                )

                if region_chart is not None:
                    show_chart(region_chart)
                else:
                    st.info("No regional profit data available.")

            else:

                st.info("No regional profit data available.")

        # ======================================
        # MONTHLY SALES TREND
        # ======================================

        st.divider()

        st.markdown(
            '<div style="color:#2878B5;font-size:12px;'
            'font-weight:750;letter-spacing:2px;">'
            'TIME SERIES ANALYSIS</div>',
            unsafe_allow_html=True
        )

        st.subheader("Monthly Sales Trend")

        monthly_df = pd.DataFrame(
            dashboard["monthly_sales"]
        )

        if not monthly_df.empty:

            monthly_chart = make_monthly_chart(
                monthly_df
            )

            if monthly_chart is not None:
                show_chart(monthly_chart)
            else:
                st.info("No monthly sales data available.")

        else:

            st.info("No monthly sales data available.")

        # ======================================
        # FILTERED DATA EXPORT
        # ======================================
        st.markdown('<div id="data-exports"></div>', unsafe_allow_html=True)
        st.divider()

        st.markdown(
            '<div style="color:#2878B5;font-size:12px;'
            'font-weight:750;letter-spacing:2px;">'
            'EXPORT YOUR DATA</div>',
            unsafe_allow_html=True
        )

        st.subheader("Download Filtered Data")

        st.caption(
            "Export records matching your selected filters."
        )

        if st.button(
            "Prepare CSV Download",
            key="prepare_filtered_csv"
        ):

            try:

                export_response = httpx.get(
                    f"{API_URL}/export-data",
                    params={
                        "start_date": start_date.isoformat(),
                        "end_date": end_date.isoformat(),
                        "category": selected_category
                    },
                    timeout=60.0
                )

                export_response.raise_for_status()

                export_data = export_response.json()

                export_df = pd.DataFrame(
                    export_data["data"]
                )

                st.session_state["filtered_export"] = {
                    "csv": export_df.to_csv(
                        index=False
                    ).encode("utf-8-sig"),
                    "records": export_data["total_records"]
                }

                st.success(
                    f"{export_data['total_records']} records ready for download."
                )

            except Exception as error:

                st.error(f"CSV export failed: {error}")

        if st.session_state["filtered_export"] is not None:

            st.download_button(
                label="⬇️ Download Filtered CSV",
                data=st.session_state["filtered_export"]["csv"],
                file_name="superstore_filtered_data.csv",
                mime="text/csv",
                key="download_filtered_csv"
            )

    else:

        st.info(
            "Please select both a start date and end date."
        )

except httpx.HTTPError as error:

    st.error(
        "Unable to connect to dashboard API. "
        "Please check that FastAPI is running."
    )

    st.caption(str(error))

except Exception as error:

    st.error(f"Unable to load dashboard: {error}")


# ==========================================
# AI DATA ASSISTANT
# ==========================================
st.markdown('<div id="ai-data-assistant"></div>', unsafe_allow_html=True)
st.divider()

st.markdown(
    '<div style="color:#2878B5;font-size:12px;'
    'font-weight:750;letter-spacing:2px;">'
    'NATURAL LANGUAGE DATA ANALYSIS</div>',
    unsafe_allow_html=True
)


st.markdown("""
<div class="ai-banner">
    <h2>🤖 Your AI Data Assistant</h2>
    <p>
        Ask questions in plain English. Generate SQL,
        explore business data, and discover insights
        using your local AI model.
    </p>
</div>
""", unsafe_allow_html=True)


# ==========================================
# SUGGESTED QUESTIONS
# ==========================================

suggested_questions = [
    "Which product category has the highest total sales?",
    "Which region generates the highest profit?",
    "Who are the top 5 customers by sales?",
    "What is the monthly sales trend?",
    "Which products generate the highest profit?",
    "What is the average discount by category?"
]

st.markdown("#### 💡 Suggested Questions")

suggestion_col1, suggestion_col2 = st.columns(2)

with suggestion_col1:

    if st.button(
        "📊 Highest Sales Category",
        use_container_width=True
    ):

        st.session_state["pending_question"] = suggested_questions[0]
        st.rerun()

    if st.button(
        "🌍 Highest Profit Region",
        use_container_width=True
    ):

        st.session_state["pending_question"] = suggested_questions[1]
        st.rerun()

    if st.button(
        "👥 Top 5 Customers",
        use_container_width=True
    ):

        st.session_state["pending_question"] = suggested_questions[2]
        st.rerun()

with suggestion_col2:

    if st.button(
        "📈 Monthly Sales Trend",
        use_container_width=True
    ):

        st.session_state["pending_question"] = suggested_questions[3]
        st.rerun()

    if st.button(
        "💰 Most Profitable Products",
        use_container_width=True
    ):

        st.session_state["pending_question"] = suggested_questions[4]
        st.rerun()

    if st.button(
        "🏷️ Average Discount",
        use_container_width=True
    ):

        st.session_state["pending_question"] = suggested_questions[5]
        st.rerun()


# ==========================================
# CHAT CONVERSATION
# ==========================================

st.divider()

st.subheader("💬 Your Conversation")

if not st.session_state["chat_history"]:

    with st.chat_message("assistant", avatar="🤖"):

        st.markdown(
            "Hello! I'm your **Ask Your Data AI assistant**. "
            "I can help you understand sales, profit, customers, "
            "products and business trends."
        )

        st.markdown(
            "Choose a suggested question above or type "
            "your own question below to get started."
        )

else:

    for index, chat in enumerate(
        st.session_state["chat_history"]
    ):

        # USER MESSAGE
        with st.chat_message("user", avatar="👤"):

            st.markdown(chat["question"])

        # ASSISTANT MESSAGE
        with st.chat_message("assistant", avatar="🤖"):

            st.markdown("### 💡 Business Insight")

            st.info(chat["insight"])

            results_df = pd.DataFrame(
                chat.get("results", [])
            )

            if not results_df.empty:

                st.markdown("#### 📊 Query Results")

                st.caption(
                    f"Found {len(results_df)} records."
                )

                # Format numeric values to 2 decimal places
                display_df = results_df.copy()

                for column in display_df.select_dtypes(include="number").columns:

                    display_df[column] = display_df[column].map(
                        lambda x: f"{x:,.2f}"
                    )

                # Display formatted results
                st.table(display_df)

                # Download original data as CSV
                st.download_button(
                    label="⬇️ Download Results as CSV",

                    data=results_df.to_csv(
                        index=False
                    ).encode("utf-8-sig"),

                    file_name=f"ai_results_{index + 1}.csv",

                    mime="text/csv",

                    key=f"chat_download_{index}"
                )

            else:

                st.info(
                    "No records found for this question."
                )

            # GENERATED SQL
            with st.expander("🧾 View Generated SQL"):

                st.code(
                    chat.get("generated_sql", ""),
                    language="sql"
                )

            # PERFORMANCE DETAILS
            performance = chat.get("performance", {})

            if performance:

                with st.expander("⚡ AI Performance Details"):

                    p1, p2, p3, p4 = st.columns(4)

                    p1.metric(
                        "SQL Generation",
                        f"{performance.get('sql_generation_seconds', 0):.2f} sec"
                    )

                    p2.metric(
                        "Database Query",
                        f"{performance.get('database_query_seconds', 0):.2f} sec"
                    )

                    p3.metric(
                        "Insight Generation",
                        f"{performance.get('insight_generation_seconds', 0):.2f} sec"
                    )

                    p4.metric(
                        "Total Response",
                        f"{performance.get('total_seconds', 0):.2f} sec"
                    )


# ==========================================
# CHAT INPUT
# ==========================================

st.divider()

st.markdown("#### Ask your next question")

st.caption(
    "Press Enter to send. You can also ask follow-up questions "
    "using your previous conversation."
)

# Process a suggested question before showing chat input.
if st.session_state["pending_question"] is not None:

    question = st.session_state["pending_question"]

    st.session_state["pending_question"] = None

else:

    question = st.chat_input(
        "Ask anything about your business data..."
    )


# ==========================================
# PROCESS QUESTION
# ==========================================

if question and question.strip():

    with st.spinner(
        "🤖 AI is thinking and analyzing your data..."
    ):

        try:

            response = httpx.post(
                f"{API_URL}/ask",

                json={
                    "question": question,
                    "chat_history": st.session_state["chat_history"]
                },

                timeout=180.0
            )

            response.raise_for_status()

            data = response.json()

            # SAVE COMPLETE CONVERSATION
            st.session_state["chat_history"].append({

                "question": question,

                "insight": data["insight"],

                "generated_sql": data["generated_sql"],

                "results": data["results"],

                "performance": data.get("performance", {})

            })

            # Refresh and display the new chat message.
            st.rerun()

        except httpx.HTTPStatusError as error:

            st.error(
                f"API error: {error.response.text}"
            )

        except httpx.RequestError as error:

            st.error(
                "Unable to connect to FastAPI. "
                "Please check that the backend is running."
            )

            st.caption(str(error))

        except Exception as error:

            st.error(
                f"Something went wrong: {error}"
            )
