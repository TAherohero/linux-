
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from datetime import datetime
import json
import uuid

app2 = FastAPI()

# 存储连接：客服1个 + 多个用户
active_connections = {
    "service": None,  # 客服
    "users": {}       # 用户 {用户ID: websocket}
}

# ===================== 客服页面（带手动刷新按钮） =====================
service_html = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <title>客服工作台</title>
    <style>
        body{max-width:1000px;margin:20px auto;font-family:Arial}
        .container{display:flex;gap:20px}
        .user-list{width:200px;border:1px solid #eee;padding:10px;border-radius:8px}
        .chat-box{flex:1;border:1px solid #eee;padding:10px;border-radius:8px}
        #messages{height:400px;overflow-y:auto;list-style:none;padding:10px}
        #messages li{margin:8px 0;padding:8px 12px;border-radius:6px}
        .to-user{background:#e3f2fd;text-align:right}
        .from-user{background:#f5f5f5;text-align:left}
        #inputArea{display:flex;gap:10px;margin-top:10px}
        #messageText{flex:1;padding:10px;border:1px solid #ddd;border-radius:6px}
        button{padding:8px 12px;background:#2196F3;color:white;border:none;border-radius:6px;cursor:pointer}
        .user-item{padding:8px;background:#f8f9fa;margin:5px 0;border-radius:4px;cursor:pointer}
        .user-item.active{background:#2196F3;color:white}
        .time{font-size:11px;color:#999}
        #refreshBtn{width:100%;margin-bottom:10px;background:#4CAF50}
    </style>
</head>
<body>
    <h1>👨💻 客服工作台</h1>
    <div class="container">
        <div class="user-list">
            <button id="refreshBtn" onclick="refreshUserList()">🔄 刷新在线用户</button>
            <h4>在线用户</h4>
            <div id="userList"></div>
        </div>
        <div class="chat-box">
            <ul id="messages"></ul>
            <div id="inputArea">
                <input type="text" id="messageText" placeholder="回复消息..." />
                <button onclick="sendMessage()">发送</button>
            </div>
        </div>
    </div>

    <script>
        const ws = new WebSocket("ws://"+window.location.host+"/ws?role=service");
        const messages = document.getElementById('messages');
        const userList = document.getElementById('userList');
        let currentUserId = null;
        let lastUserList = [];

        ws.onmessage = (e)=>{
            const data = JSON.parse(e.data);
            if(data.type === "user_list"){
                lastUserList = data.users;
                renderUserList(data.users);
                return;
            }
            addMessage(data, false);
        };

        // 手动刷新
        function refreshUserList(){
            renderUserList(lastUserList);
            alert("已刷新在线用户！");
        }

        function renderUserList(users){
            userList.innerHTML = "";
            users.forEach(uid=>{
                const div = document.createElement('div');
                div.className = "user-item";
                div.textContent = "用户 "+uid.slice(0,4);
                div.onclick = ()=>{
                    currentUserId = uid;
                    document.querySelectorAll('.user-item').forEach(i=>i.classList.remove('active'));
                    div.classList.add('active');
                };
                userList.appendChild(div);
            });
        }

        function sendMessage(){
            const content = document.getElementById("messageText").value.trim();
            if(!content || !currentUserId) return alert("请选择左侧用户！");
            ws.send(JSON.stringify({to:currentUserId, content}));
            addMessage({content, time:new Date().toLocaleTimeString()}, true);
            document.getElementById("messageText").value = "";
        }

        function addMessage(data, isSelf){
            const li = document.createElement('li');
            li.className = isSelf ? "to-user" : "from-user";
            li.innerHTML = `<div class="time">${data.time}</div>${data.content}`;
            messages.appendChild(li);
            messages.scrollTop = messages.scrollHeight;
        }
    </script>
</body>
</html>
"""

# ===================== 用户页面 =====================
user_html = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <title>在线咨询</title>
    <style>
        body{max-width:500px;margin:20px auto;font-family:Arial}
        #messages{list-style:none;padding:10px;height:400px;overflow-y:auto;border:1px solid #eee;border-radius:8px}
        #messages li{margin:8px 0;padding:8px 12px;border-radius:6px}
        .user-msg{background:#e3f2fd;text-align:right}
        .service-msg{background:#f5f5f5;text-align:left}
        #inputArea{display:flex;gap:10px;margin-top:10px}
        #messageText{flex:1;padding:10px;border:1px solid #ddd;border-radius:6px}
        button{padding:10px 20px;background:#2196F3;color:white;border:none;border-radius:6px;cursor:pointer}
        .time{font-size:11px;color:#999}
    </style>
</head>
<body>
    <h1>💬 在线客服咨询</h1>
    <ul id="messages"></ul>
    <div id="inputArea">
        <input type="text" id="messageText" placeholder="输入咨询内容..." />
        <button onclick="sendMessage()">发送</button>
    </div>

    <script>
        const ws = new WebSocket("ws://"+window.location.host+"/ws?role=user");
        const messages = document.getElementById('messages');

        ws.onmessage = (e)=>{
            const data = JSON.parse(e.data);
            addMessage(data.content, false, data.time);
        };

        function sendMessage(){
            const content = document.getElementById("messageText").value.trim();
            if(!content) return;
            ws.send(content);
            addMessage(content, true);
            document.getElementById("messageText").value = "";
        }

        function addMessage(content, isUser, time){
            const li = document.createElement('li');
            li.className = isUser ? "user-msg" : "service-msg";
            const now = time || new Date().toLocaleTimeString();
            li.innerHTML = `<div class="time">${now}</div>${content}`;
            messages.appendChild(li);
            messages.scrollTop = messages.scrollHeight;
        }
    </script>
</body>
</html>
"""

# 客服入口
@app2.get("/service")
async def service_page():
    return HTMLResponse(service_html)

# 用户入口
@app2.get("/chat")
async def user_page():
    return HTMLResponse(user_html)

# WebSocket 核心
@app2.websocket("/ws")
async def ws_chat(websocket: WebSocket, role: str):
    await websocket.accept()
    user_id = None

    try:
        # 客服连接
        if role == "service":
            active_connections["service"] = websocket
            await send_user_list()
            while True:
                data = await websocket.receive_text()
                msg = json.loads(data)
                to_user = msg.get("to")
                content = msg.get("content")
                now = datetime.now().strftime("%H:%M:%S")
                if to_user in active_connections["users"]:
                    await active_connections["users"][to_user].send_text(
                        json.dumps({"content":content, "time":now})
                    )

        # 用户连接
        elif role == "user":
            user_id = str(uuid.uuid4())
            active_connections["users"][user_id] = websocket
            await send_user_list()
            while True:
                content = await websocket.receive_text()
                now = datetime.now().strftime("%H:%M:%S")
                if active_connections["service"]:
                    await active_connections["service"].send_text(
                        json.dumps({
                            "type":"msg",
                            "from":user_id,
                            "content":content,
                            "time":now
                        })
                    )

    except WebSocketDisconnect:
        if role == "service":
            active_connections["service"] = None
        if role == "user" and user_id:
            if user_id in active_connections["users"]:
                del active_connections["users"][user_id]
            await send_user_list()

# 给客服发送在线用户列表
async def send_user_list():
    if active_connections["service"]:
        try:
            users = list(active_connections["users"].keys())
            await active_connections["service"].send_text(
                json.dumps({"type":"user_list", "users":users})
            )
        except:
            active_connections["service"] = None
