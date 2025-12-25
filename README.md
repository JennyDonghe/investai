# InvestAI – Conversational Stock Research Demo

InvestAI is a FastAPI-based backend that powers a conversational AI system for stock research.
Users can ask natural-language questions about public companies, and the system combines
real-time market data, news sentiment analysis, and an LLM to generate contextual responses.

This project demonstrates backend API design, dependency management with `uv`,
and integration of external data sources with conversational AI memory.

---

## Features

- Natural-language stock queries (e.g. “How is AAPL performing this month?”)
- Automatic ticker extraction with AI
- Real-time stock price and trend retrieval
- News aggregation and sentiment analysis
- Multi-turn conversational memory stored in MongoDB
- Clean FastAPI REST interface
- Reproducible environment using `uv` + `pyproject.toml`

---

## Tech Stack

- **Backend**: FastAPI
- **AI / LLM**: OpenAI (or compatible LLM service)
- **Database**: MongoDB
- **Dependency Management**: `uv` (`pyproject.toml`, `uv.lock`)
- **Runtime**: Python 3.10+

---

## Project Structure
RESTAPI/
├── app.py # FastAPI application entry point
├── index.html # Simple frontend demo
├── static/
│ └── favicon.ico
├── services/
│ ├── data_service.py # Stock & news data retrieval
│ ├── analysis_service.py# Sentiment analysis & summaries
│ ├── ai_service.py # LLM interaction & memory logic
│ └── mongo_service.py # MongoDB persistence
├── pyproject.toml
├── uv.lock
└── README.md

Environment Variables

Create a .env file in the project root with values such as:

OPENAI_API_KEY=your_api_key_here
MONGO_URI=your_mongodb_connection_string

---

## Setup & Run

1. Install `uv`
```bash
pip install uv

2. Install dependencies
uv sync

3. Run the application
uv run uvicorn app:app --reload

The app will be available at:

http://127.0.0.1:8000