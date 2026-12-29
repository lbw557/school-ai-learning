from sentence_transformers import SentenceTransformer,util
model=SentenceTransformer('BAAI/bge-small-zh-v1.5',local_files_only=True)
tasks = [
    {"id": 1, "title": "学习 Python 编程"},
    {"id": 2, "title": "研究 FastAPI 接口开发"},
    {"id": 3, "title": "购买苹果和香蕉"},
    {"id": 4, "title": "学习 Java 编程"},
    {"id": 5, "title": "阅读数据库设计教程"},
    {"id": 6, "title": "周末户外运动"},
    {"id": 7, "title": "学习 HTML 和 CSS"},
    {"id": 8, "title": "购买牛奶和面包"}
]
texts = []
for task in tasks:
    texts.append(task["title"])
db = model.encode(texts)
def keyword_search(query):
    query=list(query)
    score=[]
    for task in tasks:
        title_score = 0
        task_title = str(task["title"])
        if task_title:
            for word in query:
                if word in task_title:
                    title_score+=1
            score.append(title_score)
        else:
            score.append(0)
    return score
def semantic_search(query:str, top_k=3):
    results=[]
    words=model.encode(query)
    scores=util.cos_sim(words,db)[0].tolist()
    for i,score in enumerate(scores):
        temp={}
        temp["id"]=tasks[i]["id"]
        temp["title"]=texts[i]
        temp["score"]=round(score, 4)
        results.append(temp)
    results.sort(key=lambda item: item["score"], reverse=True)
    results=results[:top_k]
    return results
def main():
    texts=input("please enter the words:\n")
    result_a=keyword_search(texts)
    result_b=semantic_search(texts)
    print(*result_a)
    print(*result_b)

if __name__ == "__main__":
    main()
