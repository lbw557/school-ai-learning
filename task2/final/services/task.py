from repositories.task import insert_tasks,get_tasks_by_id,get_pagination_tasks_by_status,get_pagination_tasks,update_tasks,delete_tasks
from repositories.vector import add_chroma,update_chroma,delete_chroma
from exceptions import TaskNotFound,InternalServerError
def service_create_task(task,db,request):
    row_id=insert_tasks(task,db)
    result=get_tasks_by_id(row_id,db)
    if row_id and result:
        add_chroma(row_id,result,request)
        return {"id": row_id, "title": task.title, "description": task.description, "priority": task.priority,
                "status": result["status"]}
    else:
        raise InternalServerError("failed to create task")
def service_read_task(task_id,db):
    result=get_tasks_by_id(task_id, db)
    if result:
        return dict(result)
    else:
        raise TaskNotFound("Task not found")
def service_list_tasks(db,status,pagination):
    offset = pagination["offset"]
    limit = pagination["limit"]
    if status:
        temp=get_pagination_tasks_by_status(status,limit,offset,db)
    else:
        temp=get_pagination_tasks(limit,offset,db)
    result = []
    if temp:
        for i in temp:
            result.append(dict(i))
        return result
    else:
        return []
def service_update_task(task_id,task,db,request):
    result=update_tasks(task, task_id, db)
    if result:
        if type(result)==str:
            raise TaskNotFound("Task not found")
        else:
            update_chroma(task_id, result,request)
            return result
    else:
        raise InternalServerError("failed to update task")
def service_delete_task(task_id,db,request):
    result=delete_tasks(task_id, db)
    if result:
        delete_chroma(task_id,request)
        return result
    else:
        raise TaskNotFound("Task not found")
