from pydantic import BaseModel,Field,ValidationError

class User(BaseModel):
    id:int=Field(gt=0)
    name:str=Field(min_length=2,max_length=20)
    email:str|None=None

class Task(BaseModel):
    id:int=Field(gt=0)
    title:str=Field(min_length=2,max_length=20)
    owner:User
    completed:bool=False

data = {
    "id": "1",
    "title": "Learn Python",
    "owner": {
        "id": "100",
        "name": "Tom"
    }
}
task = Task(**data)
print(task.title,task.owner.name,task.owner.id)
print(type(task.owner),type(task.owner.id))

data = {
    "id": "1",
    "title": "Learn Python",
    "owner": {
        "id": "100",
        "name": "Tom"
    }
}
try:
    task = Task(**data)
except ValidationError as e:
    print(e.errors())

class Project(BaseModel):
    id:int=Field(gt=0)
    name:str=Field(min_length=2,max_length=20)
    tasks:list[Task]=Field(min_length=1)
    tags:list[str]=Field(default=[],max_length=5)

project_data = {
    "id": 1,
    "name": "Backend",
    "tasks": [
        {
            "id": 1,
            "title": "Learn Python",
            "owner": {
                "id": 100,
                "name": "Tom"
            },
            "completed": True
        },
        {
            "id": 2,
            "title": "Learn FastAPI",
            "owner": {
                "id": 101,
                "name": "Jack"
            }
        }
    ],
    "tags": ["python", "backend"]
}
total=0
completed=0
project = Project(**project_data)
for task in project.tasks:
    total+=1
    print(task.title,task.owner.name,task.completed)
    if task.completed:
        completed+=1
print(total,completed,total-completed)

print(project.model_dump())
print(project.id,project.name)
print(project.model_dump(exclude={"tags"}))
print(project.model_dump(exclude_none=True))
print(project.model_dump(exclude_unset=True))
print(project.model_dump(exclude_defaults=True))

raw_tasks = [
    {
        "id": "1",
        "title": "Learn Python",
        "owner": {"id": 100, "name": "Tom"}
    },
    {
        "id": 2,
        "title": "A",
        "owner": {"id": 101, "name": "Jack"}
    },
    {
        "id": 3,
        "title": "Learn SQL",
        "owner": {"id": 0, "name": "Lucy"}
    },
    {
        "id": 4,
        "title": "Learn Docker",
        "owner": {"id": 102}
    },
    {
        "id": "5",
        "title": "Learn FastAPI",
        "owner": {"id": "103", "name": "David"},
        "completed": "true"
    },
    {
        "id": 6,
        "title": "Learn Redis",
        "owner": None
    }
]
valid_tasks = []
all_tasks=0
success=0
completed_tasks=0
for row in raw_tasks:
    all_tasks+=1
    try:
        task = Task(**row)
        valid_tasks.append(task)
        success += 1
        if task.completed:
            completed_tasks+=1
    except ValidationError as e:
        print(e.errors())
result=[]
for task in valid_tasks:
    result.append(task.model_dump(exclude_none=True))
new_project=[]
for task in result:
    try:
        new_project.append(Project(**task))
    except ValidationError as e:
        print("1",e.errors())