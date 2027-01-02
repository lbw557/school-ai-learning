def add_chroma(task_id,result,request):
    ids=[str(task_id)]
    title=[result["title"]]
    if result["description"]:
        metadata=[{"description":result["description"],"priority":result["priority"],"status":result["status"]}]
    else:
        metadata = [{"priority": result["priority"], "status": result["status"]}]
    embeddings=request.app.state.model.encode(title).tolist()#根据title生成向量并存入向量库
    request.app.state.collection.add(ids=ids,documents=title,embeddings=embeddings,metadatas=metadata)
def update_chroma(task_id,result,request):
    ids=[str(task_id)]
    title=[result["title"]]
    metadata=[{"description":result["description"],"priority":result["priority"],"status":result["status"]}]
    embeddings=request.app.state.model.encode(title).tolist()
    request.app.state.collection.update(ids=ids,documents=title,embeddings=embeddings,metadatas=metadata)
def delete_chroma(task_id,request):
    ids=[str(task_id)]
    request.app.state.collection.delete(ids=ids)
def collect_chroma(result,model,collection):
    ids = []
    titles = []
    metadates = []
    if result:
        for task in result:
            ids.append(str(task["id"]))
            titles.append(task["title"])
            temp = {}
            if task["description"]:
                temp["description"] = task["description"]
            temp["priority"] = task["priority"]
            temp["status"] = task["status"]
            metadates.append(temp)
    if ids:
        embeddings = model.encode(titles).tolist()
        collection.add(ids=ids, documents=titles, embeddings=embeddings, metadatas=metadates)