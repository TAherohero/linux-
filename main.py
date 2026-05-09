
from fastapi import FastAPI, Form, Request
from fastapi.responses import RedirectResponse
import logging

# 配置日志，方便调试
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Dream.Chaser 导航接口")

# 导航分发接口，和前端表单一一对应
@app.post("/api/navigate")
async def navigate(nav_id: str = Form(...), request: Request = None):
    """
    接收前端表单提交的 nav_id，重定向到对应页面
    """
    # 打印请求日志，方便调试
    client_ip = request.client.host if request else "unknown"
    logger.info(f"收到导航请求 | 客户端IP: {client_ip} | nav_id: {nav_id}")

    # 根据 nav_id 跳转不同页面（和前端 value 完全对应）
    if nav_id == "home":
        return RedirectResponse("/home.html", status_code=303)
    elif nav_id == "intro":
        return RedirectResponse("/intro.html", status_code=303)
    elif nav_id == "workspace":
        return RedirectResponse("/workspace.html", status_code=303)
    elif nav_id == "projects":
        return RedirectResponse("/projects.html", status_code=303)
    elif nav_id == "members":
        return RedirectResponse("/members.html", status_code=303)
    elif nav_id == "join":
        return RedirectResponse("/apply.html", status_code=303)

    else:
        # 非法 nav_id，跳转到首页兜底
        logger.warning(f"非法 nav_id: {nav_id}，跳转到首页")
        return RedirectResponse("/index.html", status_code=303)

# 可选：加一个测试接口，验证后端是否正常运行
@app.get("/api/ping")
async def ping():
    return {"status": "ok", "message": "后端服务正常运行"}

