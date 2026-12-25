📊 GenAI Business Data Assistant (Text-to-SQL)

An interactive AI-powered data analytics web application that allows non-technical business users to query relational databases in plain English and receive instant natural-language insights, SQL queries, data tables, and automated visualizations.

🚀 Key Features

• Natural Language to SQL: Converts plain-English business questions into executable SQLite queries (JOIN, GROUP BY, aggregations) using the Google Gemini API.
• Automated Business Summaries: Translates raw database results into clear, executive-ready answers.
• Built-in SQL Guardrails: Blocks destructive commands (DROP, DELETE, UPDATE) and enforces read-only (SELECT / WITH) execution.
• Interactive UI & Auto-Charts: Displays query results as sortable Pandas DataFrames and automatically generates bar charts for numerical comparisons.
• Query Transparency: Includes an expandable SQL viewer so analysts and recruiters can inspect the exact query generated under the hood.

🛠️ Tech Stack

• Language: Python
• Database & Data Manipulation: SQLite, Pandas
• Generative AI: Google GenAI SDK (gemini-3.5-flash-lite)
• Frontend & Deployment: Streamlit

📂 Project Structure

Show Code
Download diagram SVG

💻 Run Locally

1. Clone the repository:bash
git clone https://github.com
cd genai-sql-data-analyst
Use code with caution.
2. Install dependencies:bash
pip install -r requirements.txt
Use code with caution.
3. Run the Streamlit app:bash
streamlit run app.py
Use code with caution.
4. Enter your free API key from Google AI Studio in the sidebar and start asking business questions!