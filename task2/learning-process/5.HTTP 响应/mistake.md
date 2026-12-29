问题出在代码里有多处**严重错误**，导致所有接口都返回 500 Internal Server Error。主要问题如下：

### 1. 最致命的错误：把类当成了实例用（几乎所有写操作都挂）

你写了：

```python
Response.status_code = 409
Response.status_code = 404
Response.status_code = 204
```

`Response` 是**类**，不是实例。正确做法是注入一个 `response: Response` 参数，然后修改这个实例：

```python
async def tasks_post(request: Request, task_id: int, response: Response):
    if task_id in tasks:
        response.status_code = 409
        return {"message": "task already exists"}
    ...
```

同理，`tasks_put` 和 `tasks_delete` 也需要加上 `response: Response` 参数。

### 2. `request.json()` 只能读取一次

在 POST 和 PUT 里你写了两次：

```python
tasks[task_id] = await request.json()
return JSONResponse(content=await request.json(), ...)
```

第二次读取会报错（body 已经被消费）。正确写法：

```python
data = await request.json()
tasks[task_id] = data
return JSONResponse(content=data, status_code=201, headers={"Location": f"/tasks/{task_id}"})
```

### 3. GET `/tasks` 的返回值问题

```python
def tasks(response: Response):
    response.headers["X-Total-Count"] = str(len(tasks))
    return tasks   # 这里返回的是 dict，FastAPI/Starlette 会尝试序列化，但如果你的 tasks 字典键是 int，有时会有问题
```

更稳妥的写法是：

```python
return JSONResponse(content=tasks, headers={"X-Total-Count": str(len(tasks))})
```

或者保证 `tasks` 的 key 是字符串。

### 4. 其他细节问题

- POST 成功时应该返回 **201**，而不是默认的 200。
- DELETE 成功时返回 `None` 或空 body + 204 是对的，但需要正确设置 `response.status_code = 204`。
- 变量名 `tasks` 既是全局字典又是函数名，容易混淆（虽然不是直接导致 500 的原因）。

### 推荐修正后的关键代码结构

```python
from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse

# 假设 tasks 是全局 dict
tasks = {1: {"name": "Python", "enabled": True}, 2: {...}}

@d_task.get("/tasks")
def get_tasks(response: Response):
    response.headers["X-Total-Count"] = str(len(tasks))
    return tasks

@d_task.get("/tasks/{task_id}")
def get_task(task_id: int):
    if task_id in tasks:
        return tasks[task_id]
    return JSONResponse(content={"message": "task not found"}, status_code=404)

@d_task.post("/tasks/{task_id}")
async def create_task(request: Request, task_id: int, response: Response):
    if task_id in tasks:
        response.status_code = 409
        return {"message": "task already exists"}
    
    data = await request.json()
    tasks[task_id] = data
    response.status_code = 201
    response.headers["Location"] = f"/tasks/{task_id}"
    return data

@d_task.put("/tasks/{task_id}")
async def update_task(request: Request, task_id: int, response: Response):
    if task_id not in tasks:
        response.status_code = 404
        return {"message": "task not found"}
    
    data = await request.json()
    tasks[task_id] = data
    return data

@d_task.delete("/tasks/{task_id}")
async def delete_task(task_id: int, response: Response):
    if task_id not in tasks:
        response.status_code = 404
        return {"message": "task not found"}
    
    del tasks[task_id]
    response.status_code = 204
    return None   # 或者直接 return
```

**核心原因总结**：  
所有 500 错误几乎都是因为你直接操作了 `Response` 类（而不是实例）+ 重复读取 `request.json()` 导致的异常。把这两点修好后，接口应该就能正常工作了。