from textblob import TextBlob
from services.ai_service import ask_ai


def analyze_sentiment(news_list):
    """
    输入: news_list = [ {title, description, ...}, {...} ]
    输出: {"score": float}
    """

    texts = []
    for n in news_list:
        if isinstance(n, dict):
            text = n.get("description") or n.get("title") or ""
        else:
            text = str(n)

        texts.append(text)

    if not texts:
        return {"score": 0}

    scores = [TextBlob(t).sentiment.polarity for t in texts]
    avg_score = sum(scores) / len(scores)

    return {"score": avg_score}


def generate_ai_summary(ticker, stock, sentiment, news):
    """
    使用 OpenAI 生成 summary
    """

    prompt = (
        f"Please generate a short financial analysis summary for stock {ticker}.\n\n"
        f"Here is the data:\n"
        f"- Latest Price: {stock['latest_price']:.2f}\n"
        f"- Monthly Change: {stock['month_change']:.2f}\n"
        f"- Sentiment Score: {sentiment['score']:.2f}\n"
        f"- Number of News Articles: {len(news)}\n\n"
        f"Write 3–5 sentences in a friendly and concise style."
    )

    return ask_ai(prompt)
