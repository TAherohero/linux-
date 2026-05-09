
from fastapi import FastAPI, Form
import json
import os

app1 = FastAPI()

# 保存报名数据的文件
FILE_PATH = "apply1.json"

# 初始化文件不存在就创建
if not os.path.exists(FILE_PATH):
    with open(FILE_PATH, "w", encoding="utf-8") as f:
        json.dump([], f, ensure_ascii=False, indent=2)

@app1.post("/api/apply")
async def apply(
    name: str = Form(...),
    contact: str = Form(...),
    reason: str = Form(...)
):
    # 组装一条报名数据
    new_data = {
        "name": name,
"contact": contact,
"reason": reason
    }


    # 读取旧数据
    with open(FILE_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    # 追加新报名
    data.append(new_data)

    # 写回文件保存
    with open(FILE_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    # 提交后跳回首页
    from fastapi.responses import RedirectResponse
    return RedirectResponse("/success.html", status_code=303)

