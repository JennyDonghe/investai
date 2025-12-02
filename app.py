from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from typing import List, Dict
from uuid import uuid4

from services.data_service import get_stock_data, get_news
from services.analysis_service import analyze_sentiment
from services.ai_service import generate_summary

from services.mongo_service import save_query



app = FastAPI(title="Example API")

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
    query = req.query.strip()

    # Extract ticker (simplest version: last word)
    ticker = query.split()[-1].upper()

    # Fetch stock + news
    stock = get_stock_data(ticker)
    news = get_news(ticker)

    if stock is None:
        return {"error": f"Invalid ticker: {ticker}"}

    # Analyze sentiment
    sentiment = analyze_sentiment(news)

    # AI response
    summary = generate_summary(ticker, stock, sentiment, news)

    save_query(query, {
    "stock": stock,
    "sentiment": sentiment,
    "news": news,
    "summary": summary
   })


    return {
        "ticker": ticker,
        "stock": stock,
        "sentiment": sentiment,
        "news_count": len(news),
        "response": summary,
        "articles": news
    }