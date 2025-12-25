from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from typing import List, Dict
from uuid import uuid4
from fastapi import FastAPI
from services.data_service import get_stock_data, get_news
from services.analysis_service import analyze_sentiment, generate_ai_summary
from services.ai_service import ask_ai_with_memory, extract_ticker_with_ai



from services.mongo_service import save_message, get_conversation
from fastapi.staticfiles import StaticFiles



app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/favicon.ico", include_in_schema=False)
def favicon():
    return FileResponse("static/favicon.ico")


def get_last_ticker_from_history(history):
    for msg in reversed(history):
        content = msg.get("content", "")
        if isinstance(content, str) and content.startswith("ticker:"):
            return content.split(":", 1)[1].strip().split()[0]
    return None


@app.get("/")
def read_frontend():
    return FileResponse("index.html")


class ItemIn(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    price: float = Field(..., ge=0)
    tags: List[str] = []

class Item(ItemIn):
    id: str

DB: Dict[str, Item] = {}

@app.get("/items", response_model=List[Item])
def list_items():
    return list(DB.values())

@app.post("/items", response_model=Item, status_code=201)
def create_item(item: ItemIn):
    iid = str(uuid4())
    obj = Item(id=iid, **item.model_dump())
    DB[iid] = obj
    return obj

@app.get("/items/{item_id}", response_model=Item)
def get_item(item_id: str):
    if item_id not in DB:
        raise HTTPException(status_code=404, detail="Not found")
    return DB[item_id]

@app.put("/items/{item_id}", response_model=Item)
def update_item(item_id: str, item: ItemIn):
    if item_id not in DB:
        raise HTTPException(status_code=404, detail="Not found")
    DB[item_id] = Item(id=item_id, **item.model_dump())
    return DB[item_id]

@app.delete("/items/{item_id}", status_code=204)
def delete_item(item_id: str):
    if item_id not in DB:
        raise HTTPException(status_code=404, detail="Not found")
    del DB[item_id]
    return

class QueryRequest(BaseModel):
    query: str


@app.post("/query")
def handle_query(req: QueryRequest):
    user_id = "default_user"
    user_message = req.query.strip()

    save_message(user_id, "user", user_message)

    history = get_conversation(user_id)

    # 识别 ticker
    ticker = extract_ticker_with_ai(user_message)

    # 如果没识别到 ticker → 从记忆里取
    if not ticker:
        ticker = get_last_ticker_from_history(history)

    if not ticker:
        reply = "I couldn't determine which stock you're referring to."
        save_message(user_id, "assistant", reply)
        return {"response": reply}
    print(f"Identified ticker: {ticker}")
    # 获取真实市场数据
    stock = get_stock_data(ticker)
    news = get_news(ticker)
    sentiment = analyze_sentiment(news)

    if stock is None:
        reply = f"The ticker '{ticker}' seems invalid."
        save_message(user_id, "assistant", reply)
        return {"response": reply}

    # 判定是不是首次询问
    # 判定是不是首次询问
    previous_tickers = []
    for msg in history:
        content = msg.get("content", "")
        if isinstance(content, str) and content.startswith("ticker:"):
            previous_tickers.append(content.split(":", 1)[1].strip().split()[0])

    first_time_asking = ticker not in previous_tickers



    # 第一次问 → 用 summary 模板
    if first_time_asking:
        save_message(user_id, "assistant", f"ticker: {ticker}")
        summary = generate_ai_summary(ticker, stock, sentiment, news)
        
        save_message(user_id, "assistant", summary)
        return {"response": summary}

    # ✨ 后续提问 → 使用深度聊天模式

    news_text = "\n".join([
        f"- {n.get('title')} : {n.get('description')}"
        for n in news
    ])

    data_message = (
        f"ticker: {ticker}\n"
        f"latest_price: {stock['latest_price']}\n"
        f"month_change: {stock['month_change']}\n"
        f"sentiment: {sentiment['score']}\n"
        f"news_count: {len(news)}\n"
        f"news:\n{news_text}"
    )

    save_message(user_id, "assistant", data_message)

    full_history = get_conversation(user_id)

    # AI 生成回复（安全模式）
    try:
        reply = ask_ai_with_memory(user_id, user_message, full_history)
    except Exception as e:
        reply = f"AI Error: {e}"

    save_message(user_id, "assistant", reply)

    return {
        "response": reply,
        "ticker": ticker,
        "stock": stock,
        "sentiment": sentiment,
        "news_count": len(news),
        "articles": news
    }
