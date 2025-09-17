from dataclasses import asdict, dataclass
from pathlib import Path
import csv,json

#@dataclass，然后 asdict(p) 就合法了。
@dataclass
class Person:
    id:int
    name:str
    score:int
    def __init__(self,id, name, score):
        self.id = id
        self.name = name
        self.score = score
    #！！！注意：java的toString返回的值重写了，但并不是json格式
    def __str__(self):
        return {"id": self.id, "name": self.name, "score": self.score}
    # 一个语义更清晰的导出方法
    def to_dict(self):
        return asdict(self)
#test data
data = [
    {"id": 1, "name": "Alice", "score": 95},
    {"id": 2, "name": "Bob",   "score": 82},
    {"id": 3, "name": "Cara",  "score": 88},
]

#csv output path
out = Path(__file__).parent / "data.csv"

# 写 CSV（Windows 下 newline='' 很关键；Excel 友好可用 utf-8-sig）
with out.open("w", encoding="utf-8-sig",newline="") as f:
    w = csv.DictWriter(f, fieldnames=["id", "name", "score"])
    w.writeheader()
    w.writerows(data)

rows =[]
#read
with out.open("r",newline="",encoding="utf-8-sig") as f:
    for row in csv.DictReader(f):
        # 保险起见，去掉任何潜在的 BOM 前缀
        row = {k.lstrip("\ufeff"): v for k, v in row.items()}
        if int(row["score"]) >= 85:
            person = Person(row["id"], row["name"], row["score"])
            rows.append(person)
# 打印为易读的结构
print("score >= 85 :",
      #dataclass配套方法
      # [asdict(p) for p in rows])
#类似java的tostring
[person.__str__() for person in rows])


#json output path
jsonOut = Path(__file__).parent
#write
with (jsonOut / "users.json").open("w", encoding="utf-8") as f:
    # json.dump(rows.__str__(),f,ensure_ascii=False,indent=2)
    json.dump([p.to_dict() for p in rows], f,ensure_ascii=False, indent=2)
#read
with (jsonOut / "users.json").open("r", encoding="utf-8") as f:
    loaded = [Person(**obj) for obj in json.load(f)]
print("高分用户：", [person.name for person in loaded])