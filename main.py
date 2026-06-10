from fastapi import FastAPI, Request, Response
from fastapi.responses import HTMLResponse
from agent import ConversationAgent
from dotenv import load_dotenv
import json
from pathlib import Path
from datetime import datetime

load_dotenv()

app = FastAPI()
conversations = {}
OUTCOMES_FILE = Path("call_outcomes.json")

def save_outcome(data: dict):
    outcomes = json.loads(OUTCOMES_FILE.read_text()) if OUTCOMES_FILE.exists() else []
    data["timestamp"] = datetime.now().isoformat()
    outcomes.append(data)
    OUTCOMES_FILE.write_text(json.dumps(outcomes, indent=2))

@app.get("/", response_class=HTMLResponse)
async def home():
    return """
    <html><body style="font-family:system-ui;max-width:600px;margin:40px auto;padding:20px;background:#1a1a2e;color:#eee;">
    <h1 style="color:#e94560;">Maple Carpet Voice Agent</h1>
    <p><a href="/simulate" style="color:#00ff88;">Open Simulator</a></p>
    <p><a href="/outcomes" style="color:#00ff88;">View Outcomes</a></p>
    </body></html>
    """

@app.get("/simulate", response_class=HTMLResponse)
async def simulate():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Voice Agent Simulator</title>
        <style>
            body { font-family: system-ui; max-width: 600px; margin: 40px auto; padding: 20px; background: #1a1a2e; color: #eee; }
            .msg { padding: 12px 16px; margin: 8px 0; border-radius: 12px; }
            .agent { background: #16213e; margin-right: 40px; }
            .customer { background: #0f3460; margin-left: 40px; }
            .outcome { text-align: center; color: #00ff88; margin: 20px 0; padding: 15px; border: 1px solid #00ff88; border-radius: 8px; }
            input { width: 70%; padding: 12px; font-size: 16px; border-radius: 8px; border: none; background: #16213e; color: #eee; }
            button { padding: 12px 24px; font-size: 16px; border-radius: 8px; border: none; background: #e94560; color: white; cursor: pointer; margin-left: 8px; }
            button:hover { background: #ff6b6b; }
            #chat { min-height: 300px; border: 1px solid #333; border-radius: 12px; padding: 15px; margin-bottom: 15px; }
            h1 { color: #e94560; }
        </style>
    </head>
    <body>
        <h1>Maple Carpet Voice Agent</h1>
        <p style="color:#888;">Simulate a customer call - type responses below</p>
        <div id="chat"></div>
        <input type="text" id="input" placeholder="Type customer response..." autofocus>
        <button onclick="send()">Send</button>
        <button onclick="location.reload()" style="background:#333;">New Call</button>

        <script>
            let sessionId = Math.random().toString(36).slice(2);

            async function send() {
                const input = document.getElementById('input');
                const chat = document.getElementById('chat');
                const text = input.value.trim();
                if (!text) return;

                chat.innerHTML += '<div class="msg customer">Customer: ' + text + '</div>';
                input.value = '';

                const res = await fetch('/simulate/respond', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({session_id: sessionId, text: text})
                });
                const data = await res.json();
                chat.innerHTML += '<div class="msg agent">Agent: ' + data.response + '</div>';

                if (data.ended) {
                    chat.innerHTML += '<div class="outcome">OUTCOME: ' + data.outcome + '</div>';
                }
                chat.scrollTop = chat.scrollHeight;
            }

            document.getElementById('input').addEventListener('keypress', e => {
                if (e.key === 'Enter') send();
            });

            fetch('/simulate/start?session_id=' + sessionId)
                .then(r => r.json())
                .then(data => {
                    document.getElementById('chat').innerHTML = '<div class="msg agent">Agent: ' + data.opening + '</div>';
                });
        </script>
    </body>
    </html>
    """

@app.get("/simulate/start")
async def sim_start(session_id: str, name: str = "Sarah"):
    agent = ConversationAgent(name, "555-0100")
    conversations[session_id] = agent
    return {"opening": agent.get_opening()}

@app.post("/simulate/respond")
async def sim_respond(request: Request):
    data = await request.json()
    agent = conversations.get(data["session_id"])
    if not agent:
        return {"error": "Session not found"}

    response = agent.respond(data["text"])

    if agent.outcome:
        save_outcome(agent.get_summary())

    return {"response": response, "ended": agent.call_ended, "outcome": agent.outcome}

@app.get("/outcomes")
async def outcomes():
    if not OUTCOMES_FILE.exists():
        return {"total": 0, "calls": []}
    data = json.loads(OUTCOMES_FILE.read_text())
    summary = {
        "total": len(data),
        "booked": len([x for x in data if x.get("outcome") == "BOOKED"]),
        "interested": len([x for x in data if x.get("outcome") == "INTERESTED"]),
        "not_interested": len([x for x in data if x.get("outcome") == "NOT_INTERESTED"]),
        "do_not_call": len([x for x in data if x.get("outcome") == "DO_NOT_CALL"]),
        "wrong_number": len([x for x in data if x.get("outcome") == "WRONG_NUMBER"]),
        "calls": data[-10:]
    }
    return summary

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
