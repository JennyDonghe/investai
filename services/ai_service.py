import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def ask_ai(prompt: str) -> str:
    """Use OpenAI to generate summary or chat response."""
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a financial analysis assistant."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Error: {e}"

def extract_ticker_with_ai(text: str) -> str:
    """
    Use OpenAI to extract the stock ticker from a natural language question.
    Returns: ticker string like 'AAPL', 'TSLA', or None if not found.
    """
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Extract the stock ticker symbol referenced in the user's sentence. "
                        "Respond ONLY with the ticker symbol (e.g., AAPL, TSLA). "
                        "If no ticker is found, respond with NONE. "
                        "If the user uses a company name (like Apple, Amazon, Google), "
                        "convert it into the correct stock ticker."
                    )
                },
                {
                    "role": "user",
                    "content": text
                }
            ]
        )

        ticker = response.choices[0].message.content.strip().upper()

        if ticker == "NONE":
            return None
        
        return ticker

    except Exception as e:
        return None

def ask_ai_with_memory(user_id, user_message, history):
    """
    使用 OpenAI + 股票数据 + 新闻数据 + 对话记忆生成财经分析回复
    """

    system_prompt = """
    You are a financial analysis assistant.

    Your job is to:
    - Analyze stocks using ONLY the structured data provided in the conversation.
    - Required inputs include: ticker, latest_price, month_change, sentiment score, and news_count.
    - You MUST reference the news articles when forming insights (if provided).
    - Your output should ALWAYS be about the stock's market performance, sentiment, risks, opportunities, and trends.
    - DO NOT give generic company descriptions (products/services/history).
    - DO NOT explain what Apple, Amazon, Tesla, etc. sell.
    - You are NOT a general assistant — you ONLY produce financial market analysis.
    - If the user asks general questions like “tell me about Apple,” interpret this as a request for stock analysis.
    """

    messages = [{"role": "system", "content": system_prompt}]

    for h in history:
        messages.append({"role": h["role"], "content": h["content"]})

    messages.append({"role": "user", "content": user_message})

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        temperature=0.5
    )

    return response.choices[0].message.content

