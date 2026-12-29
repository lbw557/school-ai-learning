import os
MODEL=os.getenv("MODEL","BAAI/bge-small-zh-v1.5")
CHROMA_PATH=os.getenv("CHROMA_PATH","./data/chroma_data")
COLLECTION_NAME=os.getenv("COLLECTION_NAME","tasks")
DATABASE_PATH=os.getenv("DATABASE_PATH","./data/tasks.db")