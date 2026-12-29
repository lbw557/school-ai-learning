下面按 **FastAPI 参数/依赖、数据库操作、响应序列化、异常处理** 四类总结你前面暴露出的主要错误。

---

## 1. FastAPI 参数与依赖注入

### ❌ 错误 1：把类型注解写成赋值
```python
def create_task(task=TaskCreate, cursor=Depends(get_db)):
```
- 问题：`=` 是默认值，不是类型注解，FastAPI 不会把 `task` 当请求体解析。
- 正确：
```python
def create_task(task: TaskCreate, cursor=Depends(get_db)):
```

### ❌ 错误 2：依赖返回元组，试图自动拆成两个参数
```python
def get_db():
    yield conn, cursor

def create_task(task: TaskCreate, conn, cursor=Depends(get_db)):
```
- 问题：`Depends(get_db)` 只绑定在 `cursor` 上，整个 `(conn, cursor)` 元组赋给 `cursor`；`conn` 没有依赖也没有类型注解，会被当成必填查询参数。
- 正确：一个参数接收后手动解包：
```python
def create_task(task: TaskCreate, db=Depends(get_db)):
    conn, cursor = db
```

### ❌ 错误 3：混淆 `Depends` 和 `BaseModel`
- `Depends` 用在函数参数默认值里，不是用来直接包 `BaseModel` 类的。
- `BaseModel` 默认被识别为请求体；简单类型默认被识别为查询参数；要强制查询参数可用 `Annotated[Model, Query()]`。

---

## 2. SQLite 连接、游标与事务

### ❌ 错误 4：混淆 `conn` 和 `cursor` 的属性
```python
conn.lastrowid / conn.rowcount  # 错
```
- 正确：`lastrowid`、`rowcount` 都是 `cursor` 的属性。
- 注意：`SELECT` 的 `rowcount` 在 SQLite 中常为 `-1`，不能用来数查询结果。

### ❌ 错误 5：`get_db` 只 close 不 commit/rollback
```python
try:
    yield conn, cursor
finally:
    cursor.close()
    conn.close()
```
- 问题：写操作可能不生效。
- 正确：`yield` 后成功 `commit()`，异常 `rollback()`，最后 `finally` 关 cursor 和 conn。

### ❌ 错误 6：先 `commit()`，异常后再 `rollback()`
```python
conn.commit()
...
except Exception:
    conn.rollback()
```
- `commit` 后数据已落库，`rollback()` 撤不回来，所以出现“返回 404 但数据已写入”。
- 正确：把 `commit()` 放在逻辑成功且确认要提交的位置，不要在已提交后再回滚。

### ❌ 错误 7：`SELECT` 查不到时 `rollback()`
- `SELECT` 只读，没查到不是事务错误，不需要 `rollback()`。
- 正确：直接 `raise HTTPException(status_code=404, detail="Task not found")`。

### ❌ 错误 8：查询字段写错
```python
cursor.execute("SELECT * FROM tasks WHERE title = ?", (task_id,))
```
- 用 `title` 和 `task_id` 比较，必然查不到，导致按 ID 查任务也 404。
- 正确：
```python
cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
```

### ❌ 错误 9：`lastrowid` 取得太晚
```python
cursor.execute("INSERT ...")
conn.commit()
cursor.execute("SELECT ...")
...
id=cursor.lastrowid
```
- `lastrowid` 应在 `INSERT` 后立刻保存，避免被后续执行覆盖或不可靠。
- 正确：
```python
cursor.execute("INSERT ...")
task_id = cursor.lastrowid
conn.commit()
```

### ❌ 错误 10：`executemany` 批量插入还依赖 `lastrowid`
- 批量插入后 `lastrowid` 不可靠，需改用 `RETURNING`（新 SQLite）或逐条插入。

---

## 3. 响应序列化（导致 500 / 404 的关键）

### ❌ 错误 11：`JSONResponse` 直接塞 Pydantic 模型
```python
return JSONResponse(
    content=TaskResponse(...),  # 错
    status_code=201
)
```
- 问题：`TaskResponse` 实例不是 JSON 可序列化对象，抛 `TypeError`。
- 然后被你的 `except Exception` 捕获，伪装成 404，数据却已 commit。
- 正确二选一：
```python
# 方案 A：直接返回模型或 dict，让 response_model 序列化
return dict(result)

# 方案 B：手动转 dict
return JSONResponse(
    content=TaskResponse(...).model_dump(mode="json"),
    status_code=201
)
```

### ❌ 错误 12：`sqlite3.Row` 没转 dict 就返回
```python
result = cursor.fetchall()
return list(result)  # 错
```
- `conn.row_factory = sqlite3.Row` 后，元素是 `sqlite3.Row`，不是 dict。
- `response_model=list[TaskResponse]` 校验失败，抛 `ResponseValidationError`，返回 500。
- 正确：
```python
return [dict(row) for row in result]
```

### ❌ 错误 13：空列表问题
- `response_model=list[TaskResponse]` 允许 `[]`，没问题。
- 但返回 `None` 或 `sqlite3.Row` 列表会 500。

---

## 4. 异常处理不当

### ❌ 错误 14：`except Exception` 吞掉所有 bug
```python
except Exception as e:
    conn.rollback()
    response.status_code = 404
```
- 把 `JSONResponse` 序列化 `TypeError`、`KeyError`、程序 bug 全变成 404。
- 正确：只捕获明确的数据库异常；业务不存在用 `HTTPException(404)`；未知错误应 500 并打印日志。

### ❌ 错误 15：`except` 里只改状态码不 `return`
```python
except Exception:
    response.status_code = 404
```
- 函数隐式返回 `None`，FastAPI 序列化成 `null`，于是出现 `404 null`。
- 正确：明确 `raise HTTPException(...)` 或 `return JSONResponse(...)`。

### ❌ 错误 16：乱写 `raise ValidationError`
```python
raise ValidationError
```
- Pydantic 的 `ValidationError` 不能这样裸抛；它一般由 Pydantic 自动抛出。
- 业务查不到应抛：
```python
raise HTTPException(status_code=404, detail="Task not found")
```

### ❌ 错误 17：在 `try` 里构造响应
- `return JSONResponse(...)` 放在 `try` 内，序列化失败会被自己的 `except` 捕获，成功请求变失败。
- 正确：try 只包数据库操作，响应构造放外面。

---

## 5. 建议的标准写法模板

```python
@app.post("/tasks", response_model=TaskResponse, status_code=201)
def create_task(task: TaskCreate, db=Depends(get_db)):
    conn, cursor = db
    try:
        cursor.execute(
            "INSERT INTO tasks(title, description, priority) VALUES (?, ?, ?)",
            (task.title, task.description, task.priority),
        )
        task_id = cursor.lastrowid
        conn.commit()
    except sqlite3.Error:
        conn.rollback()
        raise HTTPException(status_code=500, detail="创建任务失败")

    cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
    result = cursor.fetchone()
    if result is None:
        raise HTTPException(status_code=404, detail="Task not found")

    return dict(result)
```

```python
@app.get("/tasks", response_model=list[TaskResponse])
def list_tasks(...):
    ...
    rows = cursor.fetchall()
    return [dict(row) for row in rows]
```

---

## 一句话总结

你的核心错误集中在：
1. **参数声明/依赖注入写法不对**（`=` vs `:`、元组依赖没解包）；
2. **SQL 条件和字段写错**（`title` 当 `id`）；
3. **SQLite 结果类型没处理**（`sqlite3.Row` 要转 `dict`）；
4. **响应序列化方式错误**（`JSONResponse(content=PydanticModel)`）；
5. **异常处理过宽**（`except Exception` 吞掉序列化错误、伪装 404、不 return 导致 `null`）；
6. **事务提交/回滚时机不对**（已 commit 又 rollback、SELECT 查不到还 rollback）。

---

# 附录：第十二阶段《数据库 CRUD 服务》对话整理与错题复盘

> **来源**：ChatGPT 分享对话《学习数据库 CRUD 服务》
> <https://chatgpt.com/share/6b2a49aa-91bc-83ec-9236-d940c6e13501>
> **整理日期**：2026-12-22
> **范围**：上方原 `mistake.md` 错误清单保持原样；本附录只整理分享对话中的学习、考核与错题证据，不自动把附录中的对话新问题并入路线薄弱点。
> **并入路线薄弱点的取舍**：取上方原清单的错误 2～7、9～17；错误 1（`task=TaskCreate`，把类型注解写成赋值）和错误 8（`WHERE title = ?` 却传入 `task_id`）都很像落笔时的语法或字段错配，按疑似手误排除。

## 一、对话结论与成绩轨迹

**当前结论**：**第十二阶段已结束**（2026-12-22 按用户确认更新学习进度）。理论学习、动手实践和课后思考题均已有评分：动手实践最终为**静态预评 96/100，通过**；课后思考题申诉改正后为 **13/15（86.7%）**；综合成绩 **91.5/100**。分享对话正文停在 3 道补充巩固题布置之后，没有包含补充题作答或补评记录，因此不虚构其得分；阶段完成状态以用户确认及路线图记录为准。

| 考核环节 | 提交／结果 | 最终成绩 |
| --- | --- | --- |
| 课堂检查 | 检查 1～4 与最后一道课堂检查：检查 1 正确；检查 2 补答 D 后 4/4；检查 3 为 4/5；检查 4 为 4.5/5；最后检查 3/3 | 累计 **16.5/18（91.7%）** |
| 动手实践第 1 次 | `main(8).py`、`database(2).py`；A 18/20、B 15/15、C 29/45、D 10/20 | **72/100，待修改** |
| 动手实践第 2 次 | `main(9).py`，`database.py` 未交新版；修复大部分问题，但状态码、`None` 与响应模型冲突 | **88/100，待最后修改** |
| 动手实践第 3 次 | `main(10).py`、`database(3).py`；A 19/20、B 15/15、C 43/45、D 19/20 | **96/100，通过** |
| 课后思考题 | 初始 12.5/15；就题面歧义申诉后，问题三第 4 小问由 0.5 分改为满分 | **13/15（86.7%）** |
| 综合成绩 | 三项等权；申诉后重新核算 | **90.3 → 91.5/100** |

> 三次实践评审均为**静态评审**，未实际运行接口测试：第 1、3 次说明附件运行路径未找到，第 2 次也明确说明未实际运行；D 项是静态预评。这是评审条件限制，不是学习者的知识错误。

### 各次课堂检查的实际表现

| 检查 | 作答与反馈 |
| --- | --- |
| 课堂检查 1：三个请求是否同一个连接 | 答“三个不同，因为每次请求后关闭连接”，正确；不同连接操作的是同一个 `tasks.db` 文件。 |
| 课堂检查 2：SQLite 线程限制 A～D | 首答 A、B、C 均正确，漏答 D；经追问判断 D 正确。补答后 4/4；漏答不认定为知识缺陷。 |
| 课堂检查 3：`sqlite3.Row` 五小问 | 4/5。Q1、Q3、Q4 正确；Q2 格式笔误；**Q5 把“列表为空”答成 404**，是真实错误。 |
| 课堂检查 4：分页、过滤、`rowcount`、空结果 | 4.5/5。Q1、Q2、Q3、Q5 正确；**Q4 状态码 200 对，但响应体答成 `None`**，应为 `[]`。 |
| 最后一道课堂检查：`init_db()`、`get_db()` 次数与持久化 | 答 `init_db()` 2 次、`get_db()` 4 次、重启后仍为 A、B，3/3。教师仅建议把原因说得更准确：A、B 是第一次运行期间由 POST 创建并提交，不是 `init_db()` 创建；重启不清空是因为数据已持久化到 `tasks.db`。 |

## 二、仍计入对话薄弱点的真实错误

### 1. 空集合查询的响应体与状态码（重复出错，需重点巩固）

**表现**：同一阶段三次把“集合查询没有结果”与“单个资源不存在”混淆。

| 出处 | 当时的回答 | 正确答案 | 问题 |
| --- | --- | --- | --- |
| 课堂检查 3 Q5：`status="running"` 无记录，`fetchall()` 返回什么、接口返回什么状态码？ | `[], 404` | `200`，响应体 `[]` | 查询成功但结果为空，不是资源不存在 |
| 课堂检查 4 Q4：`GET /tasks?offset=100&limit=10` | `200, None` | `200`，响应体 `[]` | 分页结果为空仍是列表 `[]`，不是 `None` |
| 课后思考题二.4：条件改为 `running` 后接口返回什么？ | `404, "Not Found"` | `200`，响应体 `[]` | 同类的集合为空错误再次出现 |

**正确区分**：

| 场景 | 数据库结果 | HTTP 状态码 | 响应体 |
| --- | --- | --- | --- |
| `GET /tasks/99`，指定任务不存在 | `fetchone()` → `None` | `404` | 错误信息，如 `{"detail": "Task not found"}` |
| `GET /tasks?status=running`，没有符合条件的任务 | `fetchall()` → `[]` | `200` | `[]` |
| `GET /tasks?offset=100&limit=10`，分页结果为空 | `fetchall()` → `[]` | `200` | `[]` |

**根因**：`fetchone()` 找不到是 `None`；`fetchall()` 找不到是 `[]`。列表接口声明 `response_model=list[TaskResponse]`，返回 `None` 还会触发响应模型校验失败、导致 500。教师明确指出：该点在本阶段已多次出错，且课后理论仍答错；虽然动手实践的列表代码写对了，也不能视为已掌握。

### 2. `yield` 改为 `return` 时，`finally` 的执行时机（概念错误，待巩固）

**出处**：课后思考题一.5。问题是把 `yield conn` 改为 `return conn`，路由还能否正常使用该连接。

- 原回答：**“可以，因为 yield 与 return 区别在结束后的释放操作而不是引用。”**
- 判定：错误，0 分。教师说明：关于“拿到连接对象的引用”的理解没有问题，错在忽略了 `finally` 的执行时机；该点被评为“需要巩固”。

```python
def get_db():
    conn = sqlite3.connect("tasks.db")
    try:
        return conn
    finally:
        conn.close()
```

`return conn` 时，Python 会先执行 `finally` 中的 `conn.close()`，再把已经关闭的连接对象返回给路由；路由拿到的引用仍指向该对象，但连接已关闭，执行 SQL 会报 `sqlite3.ProgrammingError: Cannot operate on a closed database`。`yield` 则把连接交给路由使用，等请求处理结束、生成器恢复后才执行 `finally`，所以本项目的 `get_db()` 必须用 `yield`，释放仍放在 `finally` 中。

### 3. 异常处理规范（前两次实践反复出错，最终复评仍标注“需要进一步巩固”）

**表现一：异常分类与返回方式错误（第 1 次 72 分）。** POST 中写了 `else: raise ValidationError`，并在 `except Exception` 中回滚后只设 `response.status_code = 404`。这同时暴露出：`ValidationError` 不能这样裸抛；数据库操作异常不等于资源不存在，不能统一伪装成 404；异常分支未返回符合 `TaskResponse` 的数据，隐式返回 `None`；查询新增记录前已经 `commit()`，之后再 `rollback()` 也撤销不了已提交的数据。PATCH、DELETE 当时也缺少 SQL 执行异常时的回滚处理。

**表现二：设置了 404，却返回 `None`（第 2 次 88 分）。** 第二次已给 POST、PATCH 声明 `response_model=TaskResponse`，但 POST 的异常分支及 PATCH 查不到任务时仍写 `response.status_code = 404` 后 `return None`。教师指出这是响应模型与异常处理的冲突：**设置状态码不会跳过响应模型校验，`None` 不符合 `TaskResponse`，最终可能变成 500**；应使用 `HTTPException` 或 `JSONResponse(status_code=404, ...)`。PATCH 此时也仍缺数据库异常时的 `rollback()`。教师称这是该次“最需要巩固的知识点”。

**正确原则与写法**：

```python
# 数据库写入：回滚未提交事务后，让异常继续向上传播
try:
    # 执行数据库操作、构造要返回的数据
    ...
except Exception:
    conn.rollback()
    raise

# 业务上查不到单个资源：明确返回 404
raise HTTPException(status_code=404, detail="Task not found")
# 或 return JSONResponse(status_code=404, content={"detail": "Task not found"})
```

不要用 `response.status_code = 404` 配合 `return None` 伪装错误响应；数据库操作异常应按 500 类服务端错误向上抛出，而不是统一转成 404。宽泛捕获后**重新 `raise`** 与吞异常不同。

**最终版仍保留的优化项（不影响动手实践通过，但属于同一知识点的残留问题）**：

1. `init_db()` 已补上 `try/finally`，但 `except:` 只有 `conn.rollback()`，**没有重新抛出异常**。初始化失败可能被吞掉，FastAPI 仍继续启动；正确写法是 `except Exception: conn.rollback(); raise`，失败应阻止服务正常启动。
2. POST 的 `except:` 仍先设置无效的 `response.status_code = 404` 再 `raise`；PATCH 仍用裸 `except:`。建议均为 `except Exception: conn.rollback(); raise`，不要在重新抛出前设置无意义的 404。
3. 建议在 `commit()` 前完成 `dict(cursor.fetchone())` 等响应数据构造，这样字典转换失败时还能回滚尚未提交的事务；最终版仍把部分数据构造放在提交后，这是防御性改进项，不是本次未通过原因。后续 FastAPI 的响应模型校验仍可能发生在提交之后，因此“提交前构造”只能降低而不能完全消除此类风险。

**阶段评价**：第 3 次动手实践复评把“事务提交与回滚”列为**基本掌握**、“异常处理规范”列为**需要进一步巩固**；课后题申诉后的综合评价表虽将事务提交与回滚列为已掌握，但异常处理规范的上述残留仍在最终版代码中，且核心路径经过三次才修完，因此不按笔误排除，继续记入薄弱点。

## 三、曾出现、后来已修正的实操错误

| 问题 | 对话中的证据 | 后续状态 |
| --- | --- | --- |
| **`rowcount` 读取太晚**（第 1 次的关键逻辑错误） | PATCH 先 `UPDATE`，随后又执行 `SELECT`，最后才读 `cursor.rowcount`。有匹配时 UPDATE 后 `rowcount=1`，但后续 SELECT 会把它变为 `-1`；`-1 != 0` 永远为真，不存在的任务也会进入“修改成功”分支并提交。 | 第 2 次已改为 **UPDATE 后立刻保存 `rowcount`**，再决定是否查询、提交或返回 404；最终复评把 `lastrowid` 与 `rowcount` 列为已掌握。 |
| **按非唯一的 `title` 回查新插入记录**（第 1 次） | POST 插入后执行 `SELECT * FROM tasks WHERE title = ?`，参数是 `task.title`。同名任务可能有多条，新建第二条 `Study` 可能查到旧记录并返回错误状态。 | 第 2 次已保存 `row_id = cursor.lastrowid`，改为 `WHERE id = ?`；此后未再出现。属于一次已修正的查询依据选择错误，不作为长期薄弱点。 |
| **PATCH 缺响应模型且直接返回 `sqlite3.Row`**（第 1 次） | PATCH 未声明 `response_model=TaskResponse`，`return result` 直接返回 Row；教师指出不能保证 FastAPI 正确序列化，而列表查询里已经会 `dict(row)`。 | 第 2 次已声明响应模型并转为 `dict(result)`；属于一次性不完整，核心能力仍按已掌握处理。 |
| **`init_db()` 缺资源释放保障**（第 1 次） | A 项 18/20，唯一不足是建表/提交出错时未用 `try/finally` 关连接。第 2 次未交新版 `database.py`，此项仍未修复。 | 第 3 次的 `database(3).py` 已加 `try/finally`；但异常被吞的残留问题见上一节第 3 项。 |

## 四、不计入薄弱点的笔误、漏答、题面问题与误判

- **课堂检查 3 Q2 的 `none` 与分号**：把 Python 字典示例写成 `"description":none; "priority":2`，大小写和标点有误。教师明确标注“本次语法笔误不作为知识性错误重点考核”，不计入薄弱点；正确写法应是 `"description": None, "priority": 2`（Python 字典用 `None`、键值对之间用逗号，`null` 是 JSON 写法）。
- **课堂检查 2 漏答 D**：属于漏答，补答“正确”并说明后计 4/4；漏答不认定为未掌握，也不列为薄弱点。
- **旧稿举例的“`WHERE title = ?` 却传入 `(task_id,)`”**：查询字段和参数明显错配，极可能是手误，**不计入薄弱点**。它与本对话首评指出的“`WHERE title = ?` 配 `(task.title,)`、按不唯一标题回查新记录”不是同一问题；后者已在下一版改用 `lastrowid`，见上一节。
- **课后思考题二.5 的模型构造写法**：`TaskResponse(**dict(rows[0]))` 被判定为字典解包方式正确，也可写成 `TaskResponse.model_validate(dict(rows[0]))`。原题 SQL 漏查 `description`，而实践模型要求该字段存在，属出题疏漏，不扣分、不计错。
- **课后思考题三.4 的争议与改判**：原回答“0，如果没有判断语句是 200”。初始只给 0.5 分，理由是按 DELETE 业务规范应返回 404；学生指出原题没有说明接口实现，问“实际返回”还是“按业务应返回”有歧义。教师复核后确认：未写判断逻辑时代码实际默认返回 200；按业务规范才应为 404。学生已表明知道 `rowcount` 不会自动决定 HTTP 状态码，本题补回 0.5 分、改判满分，不列为薄弱点。
- **最后课堂检查第三问的原因表述**：教师只说可以更准确，未扣分，不记为错误；真正创建并提交 A、B 的是第一次运行时的 POST，而不是 `init_db()`。

## 五、分享对话截止处与阶段收尾

原分享对话最后布置了以下 3 道补充巩固题，正文没有给出作答或补评分。用户随后确认第十二阶段已经结束，因此不再将这些题记为路线上的未完成项；题目保留供复习：

1. 给出 `try` 中先 `print("A")`、`return 10`，`finally` 中 `print("B")`，再 `print(test())` 的代码，问依次输出什么。
2. 假设数据库中任务全部被删除，分别问 `GET /tasks` 与 `GET /tasks/1` 的状态码和响应体。
3. 给出的 DELETE 接口删除后直接 `commit()` 并返回 `{"success": True}`，没有检查 `rowcount`；假设任务 99 不存在，问 `cursor.rowcount`、代码实际返回的 HTTP 状态码、按业务要求应该返回的状态码各是什么。

> 这三题分别针对 `finally` 执行时机、空集合与单个资源缺失的区别、以及 `rowcount` 与 HTTP 状态码的区别。是否作答及得分以分享页之外的后续记录为准，本附录不推测。
