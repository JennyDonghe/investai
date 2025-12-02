def generate_summary(ticker, stock, sentiment, news):
    """
    简易 AI summary — 项目中会最终替换为 LLM 结果
    """
    summary = (
        f"Analysis for {ticker}:\n"
        f"- Latest Price: {stock['latest_price']:.2f}\n"
        f"- Monthly Change: {stock['month_change']:.2f}\n"
        f"- Sentiment Score: {sentiment['score']:.2f}\n"
        f"- Related Articles: {len(news)}"
    )
    return summary
