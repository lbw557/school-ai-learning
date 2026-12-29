# 任务管理后端

这是一个基于 FastAPI 的任务管理 API，也是后端学习项目的最终版本。任务数据存储在 SQLite 中，任务标题经 Sentence Transformers 编码后存入 Chroma，用于中文语义检索。项目还提供 NDJSON 和 SSE 进度演示、健康检查、请求 ID 和结构化日志。

## 使用 Docker Compose 启动

安装并启动 Docker Desktop，然后在仓库的 `task2` 目录运行：

```powershell
cd final
docker compose up -d --build
docker compose ps
docker compose logs -f web
```

首次构建需要下载依赖。服务启动时会加载默认模型 `BAAI/bge-small-zh-v1.5`，首次下载模型时需要访问 Hugging Face。等容器显示 `healthy` 后，可访问 [Swagger UI](http://localhost:9000/docs) 或 [健康检查](http://localhost:9000/health)。

Compose 将宿主机的 `9000` 端口映射到容器的 `8000` 端口，并使用以下宿主机目录持久化数据。若机器上没有 D 盘，或者想使用其他存储位置，请在启动前修改 `compose.yaml` 中的挂载源路径。

| 宿主机目录 | 容器目录 | 内容 |
| --- | --- | --- |
| `D:/DockerData/task2` | `/app/data` | SQLite 数据库和 Chroma 向量索引 |
| `D:/DockerData/model-cache` | `/root/.cache/huggingface` | Hugging Face 模型缓存 |

在 `final` 目录下运行 `docker compose down` 可停止服务并移除容器，挂载目录里的数据会保留。

## 本地运行

以下命令适用于 Windows PowerShell。从 `task2` 目录进入 `final`，使用与 Docker 镜像一致的 Python 3.14。若已进入 `final`，可跳过第一行。

```powershell
cd final
python --version
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
New-Item -ItemType Directory -Path data -Force | Out-Null
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

本地运行后访问 [Swagger UI](http://localhost:8000/docs)。SQLite 会在启动时创建任务表，数据库文件的父目录需要预先存在。

### 环境变量

| 变量 | 默认值 | 用途 |
| --- | --- | --- |
| `DATABASE_PATH` | `./data/tasks.db` | SQLite 数据库文件 |
| `CHROMA_PATH` | `./data/chroma_data` | Chroma 持久化目录 |
| `COLLECTION_NAME` | `tasks` | Chroma 集合名称 |
| `MODEL` | `BAAI/bge-small-zh-v1.5` | 文本向量模型 |

## API

| 方法 | 路径 | 功能 |
| --- | --- | --- |
| GET | `/health` | 检查 SQLite 连接，成功返回 200，失败返回 503 |
| POST | `/17/tasks` | 新建任务，成功返回 201 |
| GET | `/17/tasks` | 查询任务列表，支持 `status`、`offset`、`limit` |
| GET | `/17/tasks/{task_id}` | 查询单个任务 |
| PATCH | `/17/tasks/{task_id}` | 更新任务状态 |
| DELETE | `/17/tasks/{task_id}` | 删除任务，成功返回 204 |
| GET | `/17/task/search` | 按 `keyword` 语义检索任务标题，支持 `status` 和 `limit` |
| GET | `/17/stream/sync` | 同步纯文本进度流 |
| GET | `/17/stream/async` | 异步纯文本进度流，支持 `count` 和 `interval` |
| GET | `/17/tasks/{task_id}/progress` | 以 NDJSON 逐行返回任务进度 |
| GET | `/17/sse` | SSE 进度演示 |
| GET | `/17/tasks/{task_id}/sse` | 以 SSE 推送指定任务的进度 |

新建任务需要 `title`（1–100 个字符），可选填 `description` 和 `priority`（1–5，默认 1）。初始状态为 `pending`，可通过 PATCH 改为 `running` 或 `completed`，也可以改回 `pending`。进度端点会模拟进度变化，持久化状态通过 PATCH 更新。

## 快速验证

下面的 PowerShell 命令依次检查服务、创建任务、更新状态并执行语义检索。本地运行时将 `$base` 的端口改为 `8000`。

```powershell
$base = 'http://localhost:9000'
Invoke-RestMethod "$base/health"

$body = @{ title = '整理后端学习笔记'; description = '复习 FastAPI 路由'; priority = 2 } | ConvertTo-Json
$task = Invoke-RestMethod "$base/17/tasks" -Method Post -ContentType 'application/json; charset=utf-8' -Body $body
$task

Invoke-RestMethod "$base/17/tasks/$($task.id)" -Method Patch -ContentType 'application/json' -Body '{"status":"running"}'

$keyword = [uri]::EscapeDataString('复习后端知识')
Invoke-RestMethod "$base/17/task/search?keyword=$keyword&status=running&limit=5"

& "$env:SystemRoot\System32\curl.exe" -N "$base/17/tasks/$($task.id)/sse"
```

检索结果包含任务信息和相似度 `score`。SSE 会先发送 `progress` 事件，再发送 `completed` 事件。排查接口错误时，可用响应头 `X-Request-Id` 在服务日志中查找对应的 `request_id`。

## 目录结构

| 文件或目录 | 职责 |
| --- | --- |
| `main.py` | 注册路由和中间件，启动时初始化数据库和向量索引 |
| `routers/` | HTTP 路由、参数校验和响应 |
| `schemas/` | 任务的 Pydantic 请求与响应模型 |
| `services/` | 任务、检索与流式响应逻辑 |
| `repositories/` | SQLite 操作与 Chroma 索引维护 |
| `config.py`、`database.py` | 环境变量配置和 SQLite 连接 |
| `middleware.py`、`exception_handlers.py` | 请求 ID、日志和异常响应 |
| `Dockerfile`、`compose.yaml` | 镜像构建与容器运行配置 |
|                                          |                                                |
