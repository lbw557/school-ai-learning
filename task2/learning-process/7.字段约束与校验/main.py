from pydantic import BaseModel,Field,ValidationError,field_validator

class Product(BaseModel):
    name:str=Field(min_length=2,max_length=30)
    price:float=Field(gt=0,le=10000)
    stock:int=Field(ge=0,le=1000,default=0)
    discount:int =Field(ge=0,le=100,default=100)
products = [
    {"name": "Phone", "price": 2999},
    {"name": "A", "price": 100},
    {"name": "Mouse", "price": 0},
    {"name": "Book", "price": "19.5", "stock": 10},
    {"name": "PC", "price": 5000, "stock": -1},
    {"name": "Pen", "price": 5, "discount": 101}
]
for product in products:
    try:
        a=Product(**product)
        print("成功",a.name,a.price,a.stock,a.discount)
    except ValidationError as e:
        print("失败",e)

class User(BaseModel):
    username:str=Field(min_length=3,max_length=20)
    age:int=Field(ge=18,le=120)
    role:str=Field(pattern=r"^(user|admin|guest)$",default="user")
    @field_validator("username",mode="before")
    def username_validator(cls,value):
        if value.strip().lower()!="admin":
            if isinstance(value,str):
                return value.strip()
            return value
        else:
            raise ValueError("用户名不能为 admin")
    @field_validator("role",mode="before")
    def role_validator(cls,value):
        if isinstance(value,str):
            return value.strip().lower()
        return value
    @field_validator("role")
    def after_role_validator(cls,value):
        if value!="admin" and value!="guest" and value!="user":
            raise ValueError("权限错误")
        return value

users = [
        {"username": "  Tom  ", "age": "20"},
        {"username": "   ", "age": 20},
        {"username": "Admin", "age": 25},
        {"username": "Jack", "age": 17},
        {"username": "Lucy", "age": 22, "role": " ADMIN "},
        {"username": "David", "age": 30, "role": "root"}
    ]
for user in users:
    try:
        a=User(**user)
        print("成功",a.username,a.age,a.role)
    except (ValidationError,ValueError) as e:
        print("失败",e)

class Task(BaseModel):
    title:str=Field(min_length=1,max_length=50)
    id:int=Field(gt=0)
    description:str|None=Field(default=None,max_length=200)
    priority:int=Field(default=3,ge=1,le=5)
    status:str=Field(default="pending")
    @field_validator("title",mode="before")
    def title_validator(cls,value):
        if isinstance(value,str):
            return value.strip()
        return value
    @field_validator("status",mode="before")
    def status_validator(cls,value):
        if isinstance(value,str):
            return value.strip().lower()
        return value
    @field_validator("status")
    def after_status_validator(cls,value):
        if value!="pending" and value!="running" and value!="completed":
            raise ValueError("非法任务状态")
        return value
raw_tasks = [
    {"id": 1, "title": "Study"},
    {"id": 2, "title": "  Coding  ", "priority": 5},
    {"id": 3, "title": "   "},
    {"id": 4, "title": "Read", "priority": 6},
    {"id": 5, "title": "Test", "status": " COMPLETED "},
    {"id": 6, "title": "Run", "status": "unknown"},
    {"id": -1, "title": "Write"}
]
success_tasks = []
success=0
completed = 0
failed = 0
for task in raw_tasks:
    try:
        a=Task(**task)
        success_tasks.append(a)
        success += 1
        if a.status == "completed":
            completed += 1
    except (ValidationError,ValueError) as e:
        failed+=1
        print(e.errors())
print(f"成功:{success},失败:{failed},已完成:{completed}")
