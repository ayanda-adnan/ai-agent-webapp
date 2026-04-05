# ==================================================
# Multi‑Tool AI Agent (v5) with Streamlit UI
# ==================================================

import streamlit as st
import requests
import feedparser
from talipp.indicators import RSI
from langchain_groq import ChatGroq
from dotenv import load_dotenv
import os

# Load environment variables (GROQ_API_KEY from .env)
load_dotenv()

# ------------------------------------------------------------------
# Helper Functions (same as your original v5)
# ------------------------------------------------------------------
def get_price(coin: str) -> str:
    """Fetch current price from CoinGecko."""
    url = f"https://api.coingecko.com/api/v3/simple/price?ids={coin}&vs_currencies=usd"
    try:
        data = requests.get(url).json()
        return f"${data[coin]['usd']:.2f}"
    except Exception:
        return "unavailable"

def get_news() -> str:
    """Fetch top 3 crypto headlines from CoinDesk RSS."""
    try:
        feed = feedparser.parse("https://www.coindesk.com/arc/outboundfeeds/rss/")
        headlines = [entry.title for entry in feed.entries[:3]]
        return "\n".join(headlines) if headlines else "No news found."
    except Exception:
        return "News unavailable"

def get_rsi(coin: str) -> str:
    """Calculate 14-day RSI using historical data."""
    url = f"https://api.coingecko.com/api/v3/coins/{coin}/market_chart?vs_currency=usd&days=100&interval=daily"
    try:
        data = requests.get(url).json()
        prices = [p[1] for p in data['prices']]
        if len(prices) < 15:
            return "Insufficient data"
        rsi = RSI(14)
        for p in prices:
            rsi.add(p)
        current_rsi = rsi[-1]
        return f"{current_rsi:.2f}"
    except Exception:
        return "unavailable"

def ask_agent(user_input: str) -> str:
    # Load API key from environment (or directly from .env)
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        # Fallback: try to read from .env file manually (just in case)
        from dotenv import load_dotenv
        load_dotenv()
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            return "Error: GROQ_API_KEY not found. Please set it in .env file."
    
    llm = ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=0.7,
        api_key=api_key  # pass key directly
    )

    # ... rest of the function (fetch price, news, rsi, prompt) ...
    # For a complete agent, you would parse the user input to decide which tools to call.
    # Here we always fetch price, news, and RSI for Bitcoin as a demonstration.
    # In a real implementation, you would extract the coin name from the user input.
    coin = "bitcoin"
    price = get_price(coin)
    news = get_news()
    rsi = get_rsi(coin)

    prompt = f"""You are a crypto investment advisor. Use the data below to answer the user's question. Be concise, practical, and mention risks. Do not give absolute financial advice – frame as analysis.

User question: {user_input}
Data:
- Current price of {coin}: {price}
- Recent news: {news}
- 14-day RSI: {rsi}

Answer:"""
    response = llm.invoke(prompt)
    return response.content

# ------------------------------------------------------------------
# Streamlit UI (the web interface)
# ------------------------------------------------------------------
st.set_page_config(page_title="Multi‑Tool AI Agent", page_icon="🤖")
st.title("🤖 Multi‑Tool AI Agent")
st.markdown("Ask me anything about crypto, e‑commerce, real estate – I'll fetch live data and give you insights.")

# Simple login (hardcoded for demo – you can change later)
def check_password():
    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False
    if not st.session_state.authenticated:
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        if st.button("Login"):
            if username == "demo" and password == "demo123":
                st.session_state.authenticated = True
                st.rerun()
            else:
                st.error("Invalid credentials")
        return False
    return True

if check_password():
    user_input = st.text_input("Your question:", placeholder="e.g., Should I buy Bitcoin?")
    if st.button("Ask") and user_input:
        with st.spinner("Thinking..."):
            answer = ask_agent(user_input)
            st.success("Done!")
            st.write(answer)
else:
    st.stop()