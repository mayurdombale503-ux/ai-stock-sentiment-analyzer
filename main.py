# main.py
import os
import requests
import json
from dotenv import load_dotenv

# --- Configuration ---

# Load environment variables from .env file
load_dotenv()

# Get the News API key from the environment variables
NEWS_API_KEY = os.getenv("NEWS_API_KEY")

# Ollama API endpoint
OLLAMA_ENDPOINT = "http://localhost:11434/api/generate"

# The LLM model to use for analysis
MODEL_NAME = "mistral"

# The stock ticker you want to analyze
TICKER = "TCS" # Example: "AAPL", "GOOGL", "TSLA"

# Number of news articles to fetch
ARTICLE_COUNT = 3

# --- Main Functions ---

def get_stock_news(ticker: str, api_key: str, limit: int = 5) -> list:
    """Fetches recent stock news for a given ticker from the MarketAux API."""
    if not api_key:
        print("❌ Error: NEWS_API_KEY not found. Please set it in your .env file.")
        return []

    url = f"https://api.marketaux.com/v1/news/all?symbols={ticker}&filter_entities=true&language=en&limit={limit}&api_token={api_key}"
    
    print(f"📰 Fetching latest news for ${ticker}...")
    
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()  # Raise an exception for bad status codes (4xx or 5xx)
        
        data = response.json()
        articles = data.get("data", [])
        
        # Extract just the title and URL for analysis
        headlines = [{"title": article["title"], "url": article["url"]} for article in articles]
        print(f"✅ Found {len(headlines)} articles.")
        return headlines

    except requests.exceptions.RequestException as e:
        print(f"❌ Error fetching news: {e}")
        return []

# AFTER THE CHANGE - COPY THIS ENTIRE FUNCTION

# In main.py, replace the entire function with this one:

def analyze_sentiment(headline: str, ticker: str) -> dict:
    """
    Sends a headline to the local Ollama model for sentiment analysis,
    first checking for relevance to the specified ticker.
    Forces the model to return a JSON object.
    """
    # --- New, more direct prompt ---
    # This version simplifies the logic for the AI. It tells the AI to assume the
    # headline is relevant unless it's clearly about a different primary subject.
    prompt = f"""
    You are a financial analyst. Your task is to analyze the sentiment of a news headline about {ticker}.

    Analyze the following headline:
    "{headline}"

    Is the headline's primary subject {ticker}?
    - If no, respond ONLY with the JSON: {{"sentiment": "Irrelevant", "reason": "The headline's main subject is not {ticker}."}}
    - If yes, determine if the sentiment is "Bullish", "Bearish", or "Neutral" for {ticker} and provide a one-sentence reason.

    Your final response MUST be a single, valid JSON object with the keys "sentiment" and "reason".
    """

    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "format": "json",
        "stream": False
    }

    try:
        response = requests.post(OLLAMA_ENDPOINT, json=payload, timeout=60)
        response.raise_for_status()
        
        response_text = response.text
        json_content = json.loads(response_text)
        result = json.loads(json_content['response'])
        return result

    except requests.exceptions.RequestException as e:
        print(f"❌ Error connecting to Ollama: {e}")
        print("   (Is the Ollama server running? `ollama serve`)")
        return None
    except json.JSONDecodeError:
        print(f"❌ Error decoding JSON from Ollama. Raw response: {response.text}")
        return None

    try:
        response = requests.post(OLLAMA_ENDPOINT, json=payload, timeout=60)
        response.raise_for_status()
        
        # The response from Ollama with format="json" is a JSON string itself.
        # We need to parse it twice.
        response_text = response.text
        # The actual JSON content is inside the 'response' key of the outer JSON.
        json_content = json.loads(response_text)
        
        # Now, parse the inner JSON string to get the final dictionary.
        result = json.loads(json_content['response'])
        return result

    except requests.exceptions.RequestException as e:
        print(f"❌ Error connecting to Ollama: {e}")
        print("   (Is the Ollama server running? `ollama serve`)")
        return None
    except json.JSONDecodeError:
        print(f"❌ Error decoding JSON from Ollama. Raw response: {response.text}")
        return None


def main():
    """Main function to run the sentiment analysis process."""
    print("--- 📈 Local AI Stock Sentiment Analyzer ---")
    
    articles = get_stock_news(TICKER, NEWS_API_KEY, ARTICLE_COUNT)
    
    if not articles:
        print("\nCould not retrieve articles. Exiting.")
        return

    print("\n--- Analysis Results ---")
    for article in articles:
        print(f"\nAnalyzing: \"{article['title']}\"")
        
        analysis = analyze_sentiment(article['title'])
        
        if analysis:
            sentiment = analysis.get("sentiment", "Unknown")
            reason = analysis.get("reason", "No reason provided.")
            
            if sentiment == "Bullish":
                print(f"📈 Sentiment: Bullish")
            elif sentiment == "Bearish":
                print(f"📉 Sentiment: Bearish")
            else:
                print(f"😐 Sentiment: Neutral")
            
            print(f"   Reason: {reason}")
            print(f"   Source: {article['url']}")

# --- Entry Point ---
if __name__ == "__main__":
    main()