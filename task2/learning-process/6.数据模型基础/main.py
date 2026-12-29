from pydantic import BaseModel,ValidationError
class Product(BaseModel):
    name:str
    id:int
    price:float
    stock:int =0
    enabled:bool=True

p1 = Product(
    id=1,
    name="Keyboard",
    price=199.5
)

p2 = Product(
    id=2,
    name="Mouse",
    price=59,
    stock=100,
    enabled=False
)

p3 = Product(
    id=3,
    name="Monitor",
    price=999,
    stock=20
)
print(p1)
print(p2)
print(p3)
print(p1.name)
print(p2.stock)
print(p3.enabled)

test_data = [
    {"id": "1", "name": "Keyboard", "price": "199.5"},
    {"id": 2, "name": "Mouse", "price": 59, "enabled": "false"},
    {"id": "abc", "name": "Monitor", "price": 999},
    {"id": 4, "name": "Phone", "price": "abc"},
    {"id": 5, "name": "Book", "price": 20, "stock": 10.5},
    {"id": 6, "name": "Pen", "price": 5, "enabled": 1}
]
all_test = []
for index, data in enumerate(test_data, start=1):
    print(f"\n测试 {index}")

    try:
        # TODO：使用字典创建 Product 实例
        # TODO：打印实例
        # TODO：打印 id、price、stock、enabled 的实际类型
        pn=Product(**data)
        all_test.append(pn)
        print(pn)
        print(type(all_test[0].id),type(all_test[0].price),type(all_test[0].stock),type(all_test[0].enabled))
        pass
    except ValidationError as e:
        print(e)

class User(BaseModel):
    username: str
    age: int = 18
    email: str | None
    address: str | None = None
users = [
    {"username": "Tom", "email": "tom@example.com"},

    {"username": "Tom"},

    {"username": "Tom", "email": None},

    {"username": "Tom", "age": None, "email": None},

    {"username": "Tom", "email": "", "address": ""},

    {"username": None, "email": None}
]
all_user = []
for index,data in enumerate(users):
    try:
        user = User(**data)
        all_user.append(user)
        print(f"编号{index+1},成功,age:{user.age},email:{user.email},address:{user.address}")
    except ValidationError as e:
        print(f"编号{index+1},失败,失败原因:{e}")

class Task(BaseModel):
    title: str
    id:int
    priority:int=1
    completed:bool=False
    description:str|None=None
    owner:str|None

raw_tasks = [
    {
        "id": 1,
        "title": "学习FastAPI",
        "owner": "Tom"
    },
    {
        "id": "2",
        "title": "学习Pydantic",
        "priority": "3",
        "completed": "false",
        "owner": None
    },
    {
        "id": 3,
        "title": "学习SQLite"
    },
    {
        "id": 4,
        "title": "学习Docker",
        "priority": None,
        "owner": "Jack"
    },
    {
        "id": "abc",
        "title": "学习Redis",
        "owner": "Jack"
    },
    {
        "id": 6,
        "title": "学习HTTP",
        "completed": True,
        "description": "",
        "owner": "Lucy"
    },
    {
        "id": 7,
        "title": "学习SSE",
        "description": None,
        "owner": None
    }
]

valid_tasks = []
failed_count = 0

for data in raw_tasks:
    try:
        # TODO：创建 Task 实例
        temp_task = Task(**data)
        # TODO：将创建成功的实例保存到 valid_tasks
        valid_tasks.append(temp_task)
        # TODO：打印创建成功的信息
        print("创建成功")
        pass

    except ValidationError as e:
        # TODO：统计失败次数
        failed_count += 1
        # TODO：打印校验失败的信息
        print("校验失败")
        pass

completed = 0
print("\n===== 统计结果 =====")

# TODO：打印成功数量
print(f"成功数量:{len(valid_tasks)}")
# TODO：打印失败数量
print(f"失败数量:{failed_count}")
# TODO：打印所有成功任务的 id 和 title
for task in valid_tasks:
    print(f"id:{task.id},title:{task.title}")
    if task.completed:
        completed+=1
# TODO：统计 completed 为 True 的任务数量
print("完成任务数量:",completed)


