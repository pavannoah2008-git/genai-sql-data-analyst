import streamlit as st
import sqlite3
import pandas as pd
from google import genai

# 1. Page Configuration & Custom Styling
st.set_page_config(page_title="GenAI Data Analyst", page_icon="📊", layout="wide")

st.markdown("""
<style>
    .stChatMessage { border-radius: 12px; padding: 10px; }
    .block-container { padding-top: 2rem; }
</style>
""", unsafe_allow_html=True)

# 2. Sidebar Setup
with st.sidebar:
    st.title("📊 GenAI Data Analyst")
    st.caption("Natural Language to SQL Business Intelligence")
    st.divider()

    if "GEMINI_API_KEY" in st.secrets:
        api_key = st.secrets["GEMINI_API_KEY"]
        st.success("✅ API Key Active")
    else:
        api_key = st.text_input("🔑 Enter Gemini API Key:", type="password")
        st.markdown("[Get a free API key](https://google.com)")

    st.divider()
    st.subheader("🗄️ Connected Schema")
    st.code("""Customers (customer_id, name, city)
Orders (order_id, customer_id, product, amount, order_date)""", language="sql")

    if st.button("🗑️ Clear Chat History", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# 3. Main Header & Tabs
st.title("💬 AI Business Data Assistant")
st.write("Ask questions about your relational database in plain English—get instant SQL, tables, and charts.")

tab_chat, tab_data = st.tabs(["💬 AI Data Chat", "📋 Explore Database Tables"])

# Tab 2: Live Database Preview
with tab_data:
    conn = sqlite3.connect("company_database.db")
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Customers Table")
        st.dataframe(pd.read_sql_query("SELECT * FROM Customers", conn), use_container_width=True)
    with col2:
        st.subheader("Orders Table")
        st.dataframe(pd.read_sql_query("SELECT * FROM Orders", conn), use_container_width=True)
    conn.close()

# Tab 1: Interactive AI Chat
with tab_chat:
    # Initialize chat history
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Quick-click sample prompts
    st.caption("⚡ Try a sample business question:")
    q_cols = st.columns(3)
    sample_q = None
    if q_cols[0].button("🏙️ Total sales by city", use_container_width=True):
        sample_q = "Show total sales by city"
    if q_cols[1].button("🏆 Top spending customers", use_container_width=True):
        sample_q = "Who are the top customers by total spending?"
    if q_cols[2].button("📦 Revenue by product", use_container_width=True):
        sample_q = "Show total revenue for each product"

    # Display previous messages
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if "sql" in msg:
                with st.expander("🔍 View Generated SQL"):
                    st.code(msg["sql"], language="sql")
            if "df" in msg:
                st.dataframe(msg["df"], use_container_width=True)
                if len(msg["df"].columns) == 2 and pd.api.types.is_numeric_dtype(msg["df"].iloc[:, 1]):
                    st.bar_chart(msg["df"].set_index(msg["df"].columns[0]))

    # Chat input box at the bottom
    prompt_input = st.chat_input("Ask a question about customers or orders...")
    user_question = sample_q or prompt_input

    if user_question:
        if not api_key:
            st.warning("⚠️ Please enter your Gemini API Key in the left sidebar first.")
        else:
            # Show user message
            st.session_state.messages.append({"role": "user", "content": user_question})
            with st.chat_message("user"):
                st.markdown(user_question)

            # Generate AI response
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

                    with st.spinner("Analyzing data..."):
                        sql_response = client.models.generate_content(
                            model="gemini-3.5-flash-lite",
                            contents=sql_prompt
                        )
                        generated_sql = sql_response.text.strip().replace("```sql", "").replace("```", "").strip()

                        if not generated_sql.upper().startswith(("SELECT", "WITH")):
                            error_msg = f"🚨 Blocked unsafe query: `{generated_sql}`"
                            st.error(error_msg)
                            st.session_state.messages.append({"role": "assistant", "content": error_msg})
                        else:
                            conn = sqlite3.connect("company_database.db")
                            result_df = pd.read_sql_query(generated_sql, conn)
                            conn.close()

                            summary_prompt = f"""
                            User asked: "{user_question}"
                            Database returned: {result_df.to_dict(orient='records')}
                            Write a clear, concise 1-2 sentence business answer based ONLY on this data. Use ₹ for currency.
                            """
                            summary_response = client.models.generate_content(
                                model="gemini-3.5-flash-lite",
                                contents=summary_prompt
                            )
                            answer_text = summary_response.text

                            st.markdown(answer_text)
                            with st.expander("🔍 View Generated SQL"):
                                st.code(generated_sql, language="sql")
                            st.dataframe(result_df, use_container_width=True)

                            if len(result_df.columns) == 2 and pd.api.types.is_numeric_dtype(result_df.iloc[:, 1]):
                                st.bar_chart(result_df.set_index(result_df.columns[0]))

                            st.session_state.messages.append({
                                "role": "assistant",
                                "content": answer_text,
                                "sql": generated_sql,
                                "df": result_df
                            })

                except Exception as e:
                    st.error(f"Error: {e}")
