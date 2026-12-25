import streamlit as st
import sqlite3
import pandas as pd
from google import genai

# 1. Page Configuration
st.set_page_config(page_title="NexusSQL • GenAI Data Analyst", page_icon="⚡", layout="wide")

# 2. Sleek Dark-Mode SaaS CSS
st.markdown("""
<style>
    /* Global Dark Canvas & Typography */
    .stApp {
        background-color: #09090B;
        color: #FAFAFA;
    }
    .block-container {
        padding-top: 2.2rem;
        max-width: 1150px;
    }

    /* Sidebar Styling */
    section[data-testid="stSidebar"] {
        background-color: #0E0E12;
        border-right: 1px solid #27272A;
    }

    /* Top KPI Cards */
    .kpi-card {
        background: linear-gradient(145deg, #141419, #101014);
        border: 1px solid #27272A;
        border-radius: 12px;
        padding: 16px 20px;
        margin-bottom: 12px;
    }
    .kpi-label {
        font-size: 0.78rem;
        color: #A1A1AA;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        margin-bottom: 4px;
    }
    .kpi-value {
        font-size: 1.55rem;
        font-weight: 700;
        color: #FAFAFA;
    }
    .kpi-sub {
        font-size: 0.75rem;
        color: #818CF8;
        margin-top: 2px;
    }

    /* Sleek Sample Prompt Buttons */
    div.stButton > button {
        background-color: #141419;
        color: #E4E4E7;
        border: 1px solid #27272A;
        border-radius: 10px;
        padding: 0.55rem 0.9rem;
        font-size: 0.88rem;
        transition: all 0.2s ease;
    }
    div.stButton > button:hover {
        border-color: #6366F1;
        background-color: #1E1B4B;
        color: #FFFFFF;
    }

    /* Chat Bubbles */
    div[data-testid="stChatMessage"] {
        background-color: #121216;
        border: 1px solid #27272A;
        border-radius: 14px;
        padding: 14px 18px;
        margin-bottom: 10px;
    }

    /* Tabs */
    button[data-baseweb="tab"] {
        color: #A1A1AA !important;
        font-weight: 500;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #818CF8 !important;
        border-bottom-color: #6366F1 !important;
    }
</style>
""", unsafe_allow_html=True)

# Helper to fetch quick database stats
def get_db_metrics():
    conn = sqlite3.connect("company_database.db")
    total_rev = pd.read_sql_query("SELECT SUM(amount) AS rev FROM Orders", conn)["rev"].iloc[0]
    total_orders = pd.read_sql_query("SELECT COUNT(*) AS cnt FROM Orders", conn)["cnt"].iloc[0]
    total_cust = pd.read_sql_query("SELECT COUNT(*) AS cnt FROM Customers", conn)["cnt"].iloc[0]
    conn.close()
    return total_rev, total_orders, total_cust

# 3. Sidebar Setup
with st.sidebar:
    st.markdown("### ⚡ NexusSQL AI")
    st.caption("Autonomous Text-to-SQL Analytics Engine")
    st.divider()

    if "GEMINI_API_KEY" in st.secrets:
        api_key = st.secrets["GEMINI_API_KEY"]
        st.success("● Engine Online (API Key Loaded)")
    else:
        api_key = st.text_input("🔑 Gemini API Key", type="password", placeholder="Paste AIza... key")
        st.markdown("[Get a free API key →](https://google.com)")

    st.divider()
    st.markdown("#### 🗄️ Active Schema")
    st.code("""Customers
  • customer_id (PK)
  • name
  • city

Orders
  • order_id (PK)
  • customer_id (FK)
  • product
  • amount
  • order_date""", language="text")

    st.divider()
    if st.button("↺ Reset Conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# 4. SaaS Header & Live KPI Row
st.markdown("## ⚡ Business Intelligence Copilot")
st.caption("Query relational SQL databases in natural language with read-only guardrails and instant visual analytics.")

rev, orders_cnt, cust_cnt = get_db_metrics()
k1, k2, k3 = st.columns(3)
with k1:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">Total Revenue</div>
        <div class="kpi-value">₹{rev:,.0f}</div>
        <div class="kpi-sub">Live SQLite Aggregation</div>
    </div>""", unsafe_allow_html=True)
with k2:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">Total Orders</div>
        <div class="kpi-value">{orders_cnt}</div>
        <div class="kpi-sub">Across 5 Regions</div>
    </div>""", unsafe_allow_html=True)
with k3:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">Active Customers</div>
        <div class="kpi-value">{cust_cnt}</div>
        <div class="kpi-sub">Relational Schema Ready</div>
    </div>""", unsafe_allow_html=True)

# 5. Main Navigation Tabs
tab_chat, tab_data = st.tabs(["💬 AI Data Copilot", "🗄️ Relational Data Explorer"])

# Tab 2: Live Database Preview
with tab_data:
    conn = sqlite3.connect("company_database.db")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("##### `Customers` Table")
        st.dataframe(pd.read_sql_query("SELECT * FROM Customers", conn), use_container_width=True, hide_index=True)
    with c2:
        st.markdown("##### `Orders` Table")
        st.dataframe(pd.read_sql_query("SELECT * FROM Orders", conn), use_container_width=True, hide_index=True)
    conn.close()

# Tab 1: Interactive AI Chat
with tab_chat:
    if "messages" not in st.session_state:
        st.session_state.messages = []

    st.caption("QUICK PROMPTS")
    q_cols = st.columns(3)
    sample_q = None
    if q_cols[0].button("🏙️ Total sales by city", use_container_width=True):
        sample_q = "Show total sales by city"
    if q_cols[1].button("🏆 Top spending customers", use_container_width=True):
        sample_q = "Who are the top customers by total spending?"
    if q_cols[2].button("📦 Revenue by product", use_container_width=True):
        sample_q = "Show total revenue for each product"

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if "sql" in msg:
                with st.expander("View Generated SQL Query"):
                    st.code(msg["sql"], language="sql")
            if "df" in msg:
                st.dataframe(msg["df"], use_container_width=True, hide_index=True)
                if len(msg["df"].columns) == 2 and pd.api.types.is_numeric_dtype(msg["df"].iloc[:, 1]):
                    st.bar_chart(msg["df"].set_index(msg["df"].columns[0]), color="#6366F1")

    prompt_input = st.chat_input("Ask a question about customers, products, or regional revenue...")
    user_question = sample_q or prompt_input

    if user_question:
        if not api_key:
            st.warning("⚠️ Enter your Gemini API Key in the left sidebar to activate the Copilot.")
        else:
            st.session_state.messages.append({"role": "user", "content": user_question})
            with st.chat_message("user"):
                st.markdown(user_question)

            with st.chat_message("assistant"):
                try:
                    client = genai.Client(api_key=api_key)
                    schema_info = """
                    Table: Customers (customer_id, name, city)
                    Table: Orders (order_id, customer_id, product, amount, order_date)
                    """
                    sql_prompt = f"""
                    You are an expert SQLite Data Analyst. Convert the user's question into a valid SQLite SELECT query using the schema below.
                    Return ONLY the raw SQL query. Do NOT include markdown formatting like ```sql or any explanation.

                    Schema:
                    {schema_info}

                    Question: {user_question}
                    """

                    with st.spinner("Generating SQL & querying database..."):
                        sql_response = client.models.generate_content(
                            model="gemini-3.5-flash-lite",
                            contents=sql_prompt
                        )
                        generated_sql = sql_response.text.strip().replace("```sql", "").replace("```", "").strip()

                        if not generated_sql.upper().startswith(("SELECT", "WITH")):
                            error_msg = f"🚨 Security Guardrail: Blocked non-read query (`{generated_sql}`)"
                            st.error(error_msg)
                            st.session_state.messages.append({"role": "assistant", "content": error_msg})
                        else:
                            conn = sqlite3.connect("company_database.db")
                            result_df = pd.read_sql_query(generated_sql, conn)
                            conn.close()

                            summary_prompt = f"""
                            User asked: "{user_question}"
                            Database returned: {result_df.to_dict(orient='records')}
                            Write a sharp, concise 1-2 sentence executive business insight based ONLY on this data. Use ₹ for currency.
                            """
                            summary_response = client.models.generate_content(
                                model="gemini-3.5-flash-lite",
                                contents=summary_prompt
                            )
                            answer_text = summary_response.text

                            st.markdown(answer_text)
                            with st.expander("View Generated SQL Query"):
                                st.code(generated_sql, language="sql")
                            st.dataframe(result_df, use_container_width=True, hide_index=True)

                            if len(result_df.columns) == 2 and pd.api.types.is_numeric_dtype(result_df.iloc[:, 1]):
                                st.bar_chart(result_df.set_index(result_df.columns[0]), color="#6366F1")

                            st.session_state.messages.append({
                                "role": "assistant",
                                "content": answer_text,
                                "sql": generated_sql,
                                "df": result_df
                            })

                except Exception as e:
                    st.error(f"Query Execution Error: {e}")
