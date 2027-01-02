def output_chroma(result):
    final = []
    for i in range(len(result["ids"][0])):#因为只有一个keyword，所以输出格式为{ids:[[a,b...]],title:[[a,b...]]...}
        temp = {}
        temp["id"] = int(result["ids"][0][i])
        temp["title"] = result["documents"][0][i]
        temp["description"] = result["metadatas"][0][i].get("description")
        temp["priority"] = result["metadatas"][0][i]["priority"]
        temp["status"] = result["metadatas"][0][i]["status"]
        temp["score"] = 1 - result["distances"][0][i]
        final.append(temp)
    return final
def match_tasks(request,keyword,limit,status):
    words=request.app.state.model.encode(keyword)#生成keyword向量
    if request.app.state.collection.count()!=0:
        if status is not None:
            #在向量库匹配keyword向量，显示前limit条，限定status为status
            result=request.app.state.collection.query(query_embeddings=[words],n_results=limit,where={"status":status})
            if result["ids"][0]:
                final=output_chroma(result)
                return final
            else:
                return []
        else:
            result=request.app.state.collection.query(query_embeddings=[words],n_results=limit)
            final=output_chroma(result)
            return final
    else:
        return []