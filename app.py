import streamlit as st
import sqlite3
import pandas as pd
from google import genai

# 1. Page Configuration
st.set_page_config(page_title="GenAI Data Analyst", page_icon="📊", layout="centered")
st.title("📊 GenAI Business Data Assistant")
st.write("Ask questions about your company's customers and orders in plain English!")

# 2. Sidebar for API Key & Database Preview
with st.sidebar:
    st.header("⚙️ Setup")
    if "GEMINI_API_KEY" in st.secrets:
        api_key = st.secrets["GEMINI_API_KEY"]
        st.success("✅ API Key loaded securely!")
    else:
        api_key = st.text_input("Enter your Gemini API Key:", type="password")
        st.markdown("[Get a free API key here](https://google.com)")

    st.divider()
    st.subheader("📁 Database Tables")
    st.code("""Customers (customer_id, name, city)
Orders (order_id, customer_id, product, amount, order_date)""")
    
    st.divider()
    st.subheader("📁 Database Tables")
    st.code("""Customers (customer_id, name, city)
Orders (order_id, customer_id, product, amount, order_date)""")

# 3. Main Question Input
user_question = st.text_input(
    "Ask a business question:",
    placeholder="e.g., What is the total revenue generated from Chennai?"
)

if st.button("Ask AI", type="primary"):
    if not api_key:
        st.warning("⚠️ Please paste your Gemini API Key in the left sidebar first.")
    elif not user_question:
        st.warning("⚠️ Please type a question first.")
    else:
        try:
            # Initialize Gemini Client
            client = genai.Client(api_key=api_key)
            
            # Schema context for the AI
            schema_info = """
            Table: Customers (customer_id, name, city)
            Table: Orders (order_id, customer_id, product, amount, order_date)
            """
            
            # Prompt 1: Translate English to SQL
            sql_prompt = f"""
            You are an expert SQLite Data Analyst. Convert the user's question into a valid SQLite SELECT query using the schema below.
            Return ONLY the raw SQL query. Do NOT include markdown formatting like ```sql or any explanation.

            Schema:
            {schema_info}

            Question: {user_question}
            """
            
            with st.spinner("Writing SQL and querying database..."):
                sql_response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=sql_prompt
                )
                generated_sql = sql_response.text.strip().replace("```sql", "").replace("```", "").strip()
                
                # Guardrail: Allow only read-only queries
                if not generated_sql.upper().startswith(("SELECT", "WITH")):
                    st.error(f"🚨 Blocked unsafe query: {generated_sql}")
                else:
                    # Execute SQL using Pandas
                    conn = sqlite3.connect("company_database.db")
                    result_df = pd.read_sql_query(generated_sql, conn)
                    conn.close()
                    
                    # Prompt 2: Summarize the result in plain English
                    summary_prompt = f"""
                    User asked: "{user_question}"
                    Database returned this data: {result_df.to_dict(orient='records')}
                    Write a clear, concise 1-2 sentence business answer based ONLY on this data. Use ₹ for currency.
                    """
                    summary_response = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=summary_prompt
                    )
                    
                    # Display Output
                    st.success(summary_response.text)
                    
                    with st.expander("🔍 View Generated SQL Query"):
                        st.code(generated_sql, language="sql")
                        
                    st.subheader("📋 Data Result")
                    st.dataframe(result_df, use_container_width=True)
                    
                    # Auto-chart if result has 2 columns (e.g., category + number)
                    if len(result_df.columns) == 2 and pd.api.types.is_numeric_dtype(result_df.iloc[:, 1]):
                        st.subheader("📈 Visual Chart")
                        st.bar_chart(result_df.set_index(result_df.columns[0]))
                        
        except Exception as e:
            st.error(f"Error running query: {e}")
