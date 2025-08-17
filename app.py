import streamlit as st
from main import get_stock_news, analyze_sentiment # Import our existing functions

# --- Page Configuration ---
st.set_page_config(
    page_title="Local AI Stock Analyst",
    page_icon="📈",
    layout="wide"
)

# --- App Title and Description ---
st.title("📈 Local AI Stock News Sentiment Analyzer")
st.markdown("""
This app fetches the latest news for a given stock ticker and uses a local AI model (Ollama + Mistral) 
to analyze the sentiment of each headline. **It's 100% private and runs on your machine.**
""")

# --- User Input ---
ticker = st.text_input("**Enter a Stock Ticker Symbol:**", "AAPL", help="e.g., AAPL, GOOGL, TSLA, NVDA").upper()

# --- Analysis Button ---
if st.button(f"Analyze {ticker}"):
    if not ticker:
        st.error("Please enter a ticker symbol.")
    else:
        # --- Main Logic ---
        with st.spinner(f"Hold on... Fetching news and analyzing sentiment for ${ticker}..."):
            try:
                # Get news articles using the function from main.py
                # I'm using the improved prompt from our last conversation in analyze_sentiment
                articles = get_stock_news(ticker, st.secrets["NEWS_API_KEY"], limit=5)

                if not articles:
                    st.warning("No recent news articles found for this ticker.")
                else:
                    st.success(f"Found {len(articles)} articles for ${ticker}. Here's the analysis:")
                    
                    # Display analysis for each article
                    for article in articles:
                        st.write("---")
                        st.subheader(f"📄 {article['title']}")
                        
                        # Analyze sentiment using the function from main.py
                        analysis = analyze_sentiment(article['title'], ticker)
                        
                        if analysis:
                            sentiment = analysis.get("sentiment", "Unknown")
                            reason = analysis.get("reason", "No reason provided.")
                            
                            # Display sentiment with colored boxes
                            if sentiment == "Bullish":
                                st.success(f"**Sentiment: Bullish**")
                            elif sentiment == "Bearish":
                                st.error(f"**Sentiment: Bearish**")
                            elif sentiment == "Neutral":
                                st.info(f"**Sentiment: Neutral**")
                            else: # Irrelevant
                                st.warning(f"**Sentiment: Irrelevant**")
                            
                            st.write(f"**Reason:** {reason}")
                            st.link_button("Read Article", article['url'])

            except Exception as e:
                st.error(f"An error occurred: {e}")
                st.info("Please ensure the Ollama server is running and your .env file is correctly set up.")


# --- Minor modification to the analyze_sentiment function in main.py ---
# To make this work seamlessly, please make a small adjustment to your `main.py`.
# Change the function signature of `analyze_sentiment` to accept the `ticker` as an argument.
# This allows our relevance-checking prompt to work for any ticker the user enters.

# In main.py, change this line:
# def analyze_sentiment(headline: str) -> dict:
# TO:
# def analyze_sentiment(headline: str, ticker: str) -> dict:

# And update the prompt inside that function to use the ticker variable, just like in our previous discussion.
# The code above assumes you've made this change.