from routers.task import router as router_task
from routers.stream import router as router_stream
from routers.search import router as router_search
from repositories.task import init_db,select_all_tasks
from repositories.vector import collect_chroma
from fastapi import FastAPI
from contextlib import asynccontextmanager
from sentence_transformers import SentenceTransformer
import chromadb
from database import get_db
from config import MODEL,CHROMA_PATH,COLLECTION_NAME
from exception_handlers import exception_handler
from middleware import my_middleware
from routers.health import router as router_health
@asynccontextmanager
async def lifespan(app: FastAPI):
    db=get_db()
    conn,cursor=next(db)
    try:
        init_db(conn,cursor)
        app.state.model = SentenceTransformer(
            MODEL,
            local_files_only=False#不使用本地模型
        )

        app.state.chroma_client = chromadb.PersistentClient(
            path=CHROMA_PATH
        )

        app.state.collection = (
            app.state.chroma_client.get_or_create_collection(
                name=COLLECTION_NAME,
                configuration={
                    "hnsw": {"space": "cosine"}#使用余弦相似度
                }
            )
        )
        result=select_all_tasks(cursor)
        collect_chroma(result,app.state.model,app.state.collection)#在向量库中同步已存在任务
    finally:
        db.close()
    yield
app = FastAPI(lifespan=lifespan)
exception_handler(app)#报错处理
app.middleware("http")(my_middleware)#中间件
app.include_router(router_task,tags=["tasks"])
app.include_router(router_stream,tags=["stream"])
app.include_router(router_search,tags=["search"])
app.include_router(router_health,tags=["health"])