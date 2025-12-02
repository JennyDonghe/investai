from textblob import TextBlob

def analyze_sentiment(news_list):
    """
    输入: news_list = [ {title, description, ...}, {...} ]
    输出: {"score": float}
    """

    # 把每条新闻变成一个字符串（优先 description，其次 title）
    texts = []
    for n in news_list:
        if isinstance(n, dict):
            text = n.get("description") or n.get("title") or ""
        else:
            text = str(n)

        texts.append(text)

    # 避免空新闻
    if not texts:
        return {"score": 0}

    scores = [TextBlob(t).sentiment.polarity for t in texts]
    avg_score = sum(scores) / len(scores)

    return {"score": avg_score}
