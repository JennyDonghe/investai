from pymongo import MongoClient
from dotenv import load_dotenv
import os

load_dotenv()

# 从环境变量读连接字符串（安全）
MONGO_URI = os.getenv("MONGO_URI")

print("MONGO_URI =", MONGO_URI)


client = MongoClient(MONGO_URI)
db = client["project1"]   # 你想存到哪个 database

def save_query(query, result):
    db.queries.insert_one({
        "query": query,
        "result": result
    })
