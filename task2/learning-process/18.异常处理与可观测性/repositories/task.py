def init_db(conn,cursor):
    try:
        cursor.execute("CREATE TABLE IF NOT EXISTS tasks (id INTEGER PRIMARY KEY AUTOINCREMENT,title TEXT NOT NULL,description TEXT,priority INTEGER NOT NULL DEFAULT 1,status TEXT NOT NULL DEFAULT 'pending')")
        conn.commit()
    except:
        conn.rollback()

def insert_tasks(task,db):
    conn, cursor = db
    try:
        cursor.execute("INSERT INTO tasks(title,description,priority) VALUES (?,?,?)",
                   (task.title, task.description, task.priority))
        conn.commit()
        return cursor.lastrowid
    except:
        conn.rollback()
        return False
def get_tasks_by_id(task_id,db):
    conn, cursor = db
    cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
    task = cursor.fetchone()
    if task:
        return task
    else:
        return False

def get_pagination_tasks_by_status(status,limit,offset,db):
    conn, cursor = db
    cursor.execute("SELECT * FROM tasks WHERE status = ? ORDER BY id LIMIT ? OFFSET ?", (status, limit, offset))
    task = cursor.fetchall()
    if task:
        return task
    else:
       return False
def get_pagination_tasks(limit,offset,db):
    conn, cursor = db
    cursor.execute("SELECT * FROM tasks ORDER BY id LIMIT ? OFFSET ?",(limit,offset))
    task = cursor.fetchall()
    if task:
        return task
    else:
       return False
def update_tasks(task,task_id,db):
    conn, cursor = db
    try:
        cursor.execute("UPDATE tasks SET status = ? WHERE id = ?", (task.status, task_id))
        count = cursor.rowcount
        cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
        result = cursor.fetchone()
        if count!=0:
            conn.commit()
            return dict(result)
        else:
            return "could not find task"
    except:
        conn.rollback()
        return False
def delete_tasks(task_id,db):
    conn, cursor = db
    try:
        cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        count = cursor.rowcount
        if count!=0:
            conn.commit()
            return True
        else:
            conn.rollback()
            return False
    except:
        conn.rollback()
        raise
def select_all_tasks(cursor):
    cursor.execute("SELECT * FROM tasks")
    tasks = cursor.fetchall()
    return tasks
