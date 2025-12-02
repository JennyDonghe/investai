from dotenv import load_dotenv
import os

print("Running load_dotenv() ...")
load_dotenv()
print("MONGO_URI:", os.getenv("MONGO_URI"))