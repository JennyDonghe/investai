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

def save_message(user_id, role, content):
    """
    role: 'user' 或 'assistant'
    content: 文本消息
    """
    db.conversation.insert_one({
        "user_id": user_id,
        "role": role,
        "content": content
    })

def get_conversation(user_id, limit=20):
    """
    返回最近 limit 条对话
    """
    cursor = db.conversation.find(
        {"user_id": user_id}
    ).sort("_id", -1).limit(limit)

    # 按时间顺序返回
    return list(cursor)[::-1]
