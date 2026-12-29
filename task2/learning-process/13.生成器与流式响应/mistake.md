# 还剩一个问题：`Query(...)` 依然不会被解析

```python
async def async_stream(count:int=Query(default=5,ge=1,le=20),interval:float=Query(default=1.0,ge=0.1,le=5.0)):
    for i in range(1,count+1):          # ✅ 已修好：同步 for
        await asyncio.sleep(interval)
        yield f"Progress:{i*(100/count)}%"
```

`async for` 改成 `for` 是对的 ✅。但 **`Query(...)` 写在普通异步生成器上仍然无效** ❌。

---

## 为什么 `Query(...)` 在这里不生效

`Query(...)` 返回的是一个 `params.Query` 对象，它**只有 FastAPI 在路由/依赖注入阶段才会把它替换成真实值**。普通函数 `async_stream` 不经过这个阶段，所以：

```python
async for chunk in async_stream():
    ...
# count 实际是 Query 对象，不是 5
# range(1, Query对象 + 1)  →  TypeError
```

而且这个函数**不能直接当路由**（FastAPI 不会把裸异步生成器自动包成 `StreamingResponse`），必须由路由返回 `StreamingResponse(async_stream())`。

---

## ✅ 两种正确改法

### 改法 A：参数挪到路由，生成器只收普通值（推荐）

```python
import asyncio
from typing import AsyncGenerator

from fastapi import FastAPI, Query
from fastapi.responses import StreamingResponse

app = FastAPI()


async def async_stream(count: int, interval: float) -> AsyncGenerator[str, None]:
    for i in range(1, count + 1):
        await asyncio.sleep(interval)
        yield f"Progress:{i * (100 / count)}%"


@app.get("/stream")
async def stream(
    count: int = Query(default=5, ge=1, le=20),
    interval: float = Query(default=1.0, ge=0.1, le=5.0),
):
    return StreamingResponse(
        async_stream(count=count, interval=interval),
        media_type="text/event-stream",
    )
```

### 改法 B：如果这个函数本身就想当路由，不能写成生成器，要显式返回 `StreamingResponse`

```python
@app.get("/stream")
async def stream(
    count: int = Query(default=5, ge=1, le=20),
    interval: float = Query(default=1.0, ge=0.1, le=5.0),
):
    async def gen():
        for i in range(1, count + 1):
            await asyncio.sleep(interval)
            yield f"Progress:{i * (100 / count)}%"

    return StreamingResponse(gen(), media_type="text/event-stream")
```

---

## 一句话总结

| 位置                                                      | 能不能用 `Query(...)`           |
| --------------------------------------------------------- | ------------------------------- |
| 路由函数参数（`@app.get` 修饰的 `async def stream(...)`） | ✅ 会被注入真实值                |
| 普通异步生成器 `async def async_stream(...)`              | ❌ 拿到的是 `Query` 对象，不解析 |
| 依赖函数 `Depends(...)`                                   | ✅ 会被注入                      |

**规则：`Query` / `Path` / `Header` / `Depends` 只能出现在路由或依赖链里，不能放在被路由调用的普通生成器/工具函数上。** 把参数从路由传进去即可。

---

## ⚠️ 附：`Query(default=...)` 写法提示

FastAPI 0.115+ 建议改用 `Annotated`，`default` 不放 `Query(...)` 里（旧写法目前仍可用，会有 deprecation 警告）：

```python
from typing import Annotated

@app.get("/stream")
async def stream(
    count: Annotated[int, Query(ge=1, le=20)] = 5,
    interval: Annotated[float, Query(ge=0.1, le=5.0)] = 1.0,
):
    ...
```