import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# -----------------------------
# Page Config
# -----------------------------
st.set_page_config(
    page_title="Advanced Analytics Chatbot",
    layout="wide"
)

st.title("🤖 Advanced Data Science Analytics Chatbot")
st.write("Upload a dataset and ask questions in natural language.")

# -----------------------------
# Session State for Chat
# -----------------------------
if "chat" not in st.session_state:
    st.session_state.chat = []

# -----------------------------
# File Upload
# -----------------------------
uploaded_file = st.file_uploader("📂 Upload CSV Dataset", type=["csv"])

if uploaded_file:
    df = pd.read_csv(uploaded_file)

    st.success("Dataset loaded successfully!")
    st.write("### Dataset Preview")
    st.dataframe(df.head())

    numeric_cols = df.select_dtypes(include="number").columns.tolist()
    categorical_cols = df.select_dtypes(exclude="number").columns.tolist()

    # -----------------------------
    # Chat Input
    # -----------------------------
    user_query = st.text_input("💬 Ask a question", placeholder="e.g. total sales, sales by region")

    if user_query:
        st.session_state.chat.append(("You", user_query))
        q = user_query.lower()

        response = None
        chart = None

        # -----------------------------
        # Intent Detection
        # -----------------------------
        if "total" in q and numeric_cols:
            col = numeric_cols[0]
            response = f"Total {col}: {df[col].sum()}"

        elif "average" in q and numeric_cols:
            col = numeric_cols[0]
            response = f"Average {col}: {df[col].mean():.2f}"

        elif "by" in q and categorical_cols and numeric_cols:
            cat = categorical_cols[0]
            num = numeric_cols[0]
            grouped = df.groupby(cat)[num].sum()
            response = f"{num} by {cat}"
            chart = ("bar", grouped)

        elif "trend" in q or "monthly" in q:
            date_cols = df.select_dtypes(include=["datetime", "object"]).columns
            if len(date_cols) > 0 and numeric_cols:
                try:
                    df[date_cols[0]] = pd.to_datetime(df[date_cols[0]])
                    trend = df.groupby(df[date_cols[0]].dt.to_period("M"))[numeric_cols[0]].sum()
                    response = "Time-based trend analysis"
                    chart = ("line", trend)
                except:
                    response = "Date column found but couldn't parse it."

        elif "show data" in q:
            response = "Here is the full dataset:"
            st.dataframe(df)

        else:
            response = (
                "I couldn't understand. Try:\n"
                "- total\n"
                "- average\n"
                "- sales by region\n"
                "- monthly trend\n"
                "- show data"
            )

        st.session_state.chat.append(("Bot", response))

        # -----------------------------
        # Display Chat
        # -----------------------------
        st.write("### 💬 Chat")
        for speaker, msg in st.session_state.chat:
            if speaker == "You":
                st.markdown(f"**🧑 You:** {msg}")
            else:
                st.markdown(f"**🤖 Bot:** {msg}")

        # -----------------------------
        # Plot Chart
        # -----------------------------
        if chart:
            kind, data = chart
            fig, ax = plt.subplots()

            if kind == "bar":
                data.plot(kind="bar", ax=ax)
            else:
                data.plot(kind="line", marker="o", ax=ax)

            st.pyplot(fig)

else:
    st.info("👆 Upload a CSV file to start chatting.")

# -----------------------------
# Sidebar Help
# -----------------------------
st.sidebar.title("ℹ️ How to Use")
st.sidebar.write("""
1. Upload a CSV file  
2. Ask questions like:
- total sales
- average profit
- sales by region
- monthly trend
- show data
""")
