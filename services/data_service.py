import yfinance as yf
import os
import requests
from dotenv import load_dotenv
from pathlib import Path


load_dotenv(dotenv_path=Path(".") / ".env")

def get_stock_data(ticker: str):
    """
    获取股票一个月的收盘价走势与涨跌幅
    """
    try:
        stock = yf.Ticker(ticker)
        hist = stock.history(period="1mo")

        if hist.empty:
            return None

        latest_price = float(hist["Close"].iloc[-1])
        month_open = float(hist["Close"].iloc[0])
        change = latest_price - month_open

        return {
            "ticker": ticker,
            "latest_price": latest_price,
            "month_change": change
        }

    except Exception as e:
        print("Error fetching stock:", e)
        return None


def get_news(keyword: str):
    """
    使用 NewsAPI 获取相关新闻（前 5 条）
    """
    api_key = os.getenv("NEWS_API_KEY")
    if not api_key:
        print("❌ Missing NEWS_API_KEY in .env")
        return []

    url = (
        f"https://newsapi.org/v2/everything?"
        f"q={keyword}&sortBy=publishedAt&language=en&apiKey={api_key}"
    )

    try:
        data = requests.get(url).json()
        return data.get("articles", [])[:5]
    except Exception as e:
        print("Error fetching news:", e)
        return []
