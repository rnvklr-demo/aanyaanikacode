from flask import Flask, request, jsonify, render_template_string
import requests
from datetime import datetime

app = Flask(__name__)
app.secret_key = "dev-secret"


OPENROUTER_API_KEY = ""

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL = "openai/gpt-4o-mini"

HTML = r"""
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>ZoaCare — Vet at Home</title>

<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700;800&display=swap" rel="stylesheet">

<style>
:root{
  --beige-1: 
  --beige-2: 
  --blue-1: 
  --blue-2:
  --accent: 
  --muted: 
  --glass: rgba(255,255,255,0.65);
  --glass-strong: rgba(255,255,255,0.85);
  --card-shadow: 0 14px 40px rgba(18,30,40,0.08);
  --glow: rgba(74,144,184,0.18);
  --radius-lg: 18px;
  --radius-md: 12px;
}

/* reset */
*{box-sizing:border-box}
html,body{height:100%}
body{
  margin:0;
  font-family: Inter, system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial;
  -webkit-font-smoothing:antialiased;
  -moz-osx-font-smoothing:grayscale;
  background: linear-gradient(180deg, var(--beige-1), #f6fbff 60%);
  color:#0f1720;
  display:flex;
  flex-direction:column;
  height:100vh;
  overflow:hidden;
}

/* topbar */
.topbar{
  height:96px;
  display:flex;
  align-items:center;
  gap:18px;
  padding:0 28px;
  background: linear-gradient(90deg, rgba(255,255,255,0.8), rgba(255,255,255,0.6));
  border-bottom: 1px solid rgba(12,20,26,0.04);
  box-shadow: 0 8px 26px rgba(12,20,26,0.04);
}
.brand{
  display:flex;align-items:center;gap:14px;
}
.logo-mark{
  width:56px;height:56px;border-radius:14px;
  background: linear-gradient(135deg, #a6d7ef, #7fb7d3);
  display:flex;align-items:center;justify-content:center;font-weight:800;color:#fff;font-size:22px;
  box-shadow: inset 0 -6px 14px rgba(255,255,255,0.2), 0 6px 22px rgba(20,40,55,0.06);
}
.brand-title{display:flex;flex-direction:column}
.brand-title .name{font-size:20px;font-weight:800;color:#2a505f}
.brand-title .motto{font-size:13px;color:var(--muted);margin-top:3px}

/* top controls */
.controls{margin-left:auto;display:flex;align-items:center;gap:12px}
.btn{
  padding:10px 14px;border-radius:12px;border:none;font-weight:700;background:linear-gradient(180deg,var(--accent), #3b7ea3);color:white;cursor:pointer;
  box-shadow: 0 10px 26px rgba(74,144,184,0.14);
}
.ghost{
  background:transparent;border:1px solid rgba(10,20,30,0.04);padding:9px 12px;border-radius:10px;color:var(--muted);cursor:pointer;font-weight:700;
}

/* layout */
.main{
  display:grid;
  grid-template-columns: 300px 1fr 300px;
  gap:24px;
  padding:22px;
  height: calc(100% - 96px);
  overflow:hidden;
}

/* side card */
.panel{
  border-radius: var(--radius-lg);
  background: linear-gradient(180deg, var(--glass), rgba(255,255,255,0.55));
  padding:20px;
  border:1px solid rgba(12,20,26,0.04);
  box-shadow:var(--card-shadow);
  overflow:auto;
}
.panel h3{margin:0 0 10px 0;color:#2b5460;font-size:18px}
.panel p{color:#2f3f45;line-height:1.6;font-size:14px;margin-bottom:12px}

.meta-list{display:flex;flex-direction:column;gap:10px;margin-top:10px}
.meta-item{
  background: linear-gradient(180deg, rgba(255,255,255,0.95), rgba(250,248,245,0.95));
  border-radius:12px;padding:10px;border:1px solid rgba(10,20,30,0.03);
  display:flex;gap:10px;align-items:flex-start;
}

/* center chat shell */
.chat-shell{
  border-radius:22px;
  padding:20px;
  background: linear-gradient(180deg, rgba(255,255,255,0.92), rgba(250,250,250,0.88));
  border:1px solid rgba(12,20,26,0.04);
  box-shadow:0 18px 50px rgba(12,20,26,0.06);
  display:flex;flex-direction:column;overflow:hidden;
}

/* header inside chat */
.chat-top{
  display:flex;align-items:center;justify-content:space-between;padding-bottom:12px;border-bottom:1px solid rgba(12,20,26,0.03)
}
.chat-title{display:flex;flex-direction:column}
.chat-title .t{font-size:18px;color:#2b5460;font-weight:800}
.chat-title .s{font-size:13px;color:var(--muted);margin-top:2px}

/* messages area */
.messages{
  flex:1;
  padding:18px;
  overflow-y:auto;
  display:flex;
  flex-direction:column;
  gap:10px;
  -webkit-overflow-scrolling: touch;
}

/* message row */
.row{display:flex;gap:12px;align-items:flex-end;max-width:100%}
.row.user{justify-content:flex-end}
.row.bot{justify-content:flex-start}

/* avatar */
.avatar{
  width:40px;height:40px;border-radius:10px;display:flex;align-items:center;justify-content:center;font-weight:700;
  color:white;flex:0 0 40px;box-shadow:0 8px 22px rgba(10,20,30,0.06)
}
.avatar.user{background: linear-gradient(135deg,#99d2ea,#6fb2d8)}
.avatar.bot{background: linear-gradient(135deg,#f3dbc0,#efd0a7);color:#2b2b2b}

/* bubble */
.bubble{
  max-width:78%;
  padding:14px 16px;
  border-radius:14px;
  line-height:1.5;
  font-size:15px;
  white-space:pre-wrap;
  box-shadow: 0 10px 28px rgba(20,36,46,0.06);
  position:relative;
  transform-origin: left center;
  transition: transform 200ms cubic-bezier(.2,.9,.3,1), box-shadow 200ms;
}

/* glow effect — using ::after for soft outer glow */
.bubble::after{
  content: "";
  position: absolute;
  inset: -6px;
  z-index: -1;
  border-radius: 16px;
  opacity: 0;
  filter: blur(18px);
  transition: opacity 220ms;
}

/* user bubble */
.bubble.user{
  background: linear-gradient(180deg,#dff4fb,#cceff8);
  border:1px solid rgba(50,120,150,0.14);
  color:#073142;
  border-bottom-right-radius:6px;
}
.bubble.user::after{
  background: radial-gradient(circle at 20% 20%, rgba(74,144,184,0.22), rgba(74,144,184,0.06));
}

/* bot bubble */
.bubble.bot{
  background: linear-gradient(180deg,#fff8ed,#f6efe0);
  border:1px solid rgba(210,190,160,0.14);
  color:#2c2a26;
  border-bottom-left-radius:6px;
}
.bubble.bot::after{
  background: radial-gradient(circle at 80% 80%, rgba(245,200,120,0.12), rgba(245,200,120,0.02));
}

/* on hover — amplify glow */
.row:hover .bubble::after{opacity:1;transform:scale(1.02)}
.row:hover .bubble{transform: translateY(-4px);box-shadow:0 22px 48px rgba(20,36,46,0.1)}

/* timestamp */
.ts{font-size:11px;color:var(--muted);margin-top:6px}

/* composer */
.composer{
  display:flex;gap:12px;align-items:flex-end;padding-top:12px;border-top:1px solid rgba(12,20,26,0.03);
}
.composer textarea{
  flex:1;height:70px;border-radius:12px;padding:12px;border:1px solid rgba(10,20,30,0.04);font-size:15px;background:white;resize:none;
  box-shadow: inset 0 2px 8px rgba(12,20,26,0.04);
}
.chips{display:flex;gap:8px;flex-wrap:wrap}
.chip{padding:8px 12px;border-radius:999px;border:1px solid rgba(10,20,30,0.04);background:linear-gradient(180deg, rgba(255,255,255,0.95), rgba(250,250,250,0.95));cursor:pointer;font-weight:600;color:#2b5460}

/* typing indicator */
.typing{
  display:inline-flex;gap:8px;align-items:center;padding:8px 12px;border-radius:999px;background:linear-gradient(180deg,#fff8ed,#fff3db);border:1px solid rgba(200,170,120,0.08)
}
.dot{width:8px;height:8px;border-radius:999px;background:#c7c9cc;animation:jump 1.1s infinite ease-in-out}
.dot:nth-child(2){animation-delay:.12s}
.dot:nth-child(3){animation-delay:.24s}
@keyframes jump{0%{transform:translateY(0);opacity:.4}50%{transform:translateY(-6px);opacity:1}100%{transform:translateY(0);opacity:.4}}

/* footer */
.footer{
  height:56px;display:flex;align-items:center;justify-content:center;color:var(--muted);font-size:13px;border-top:1px solid rgba(12,20,26,0.02);background:transparent;
}

/* scrollbars */
.messages::-webkit-scrollbar{width:10px}
.messages::-webkit-scrollbar-thumb{background:linear-gradient(180deg, rgba(90,110,120,0.12), rgba(70,90,100,0.14));border-radius:999px}

@media (max-width: 980px){
  .main{grid-template-columns: 1fr; padding:14px; overflow:auto}
  .panel{display:none}
  .topbar{padding:0 14px;height:86px}
}
</style>
</head>
<body>

<!-- TOP BAR -->
<div class="topbar">
  <div class="brand">
    <div class="logo-mark">Z</div>
    <div class="brand-title">
      <div class="name">ZoaCare</div>
      <div class="motto">Vet at Home — Trusted AI guidance</div>
    </div>
  </div>

  <div class="controls">
    <div class="ghost" onclick="newChat()">New chat</div>
    <div class="ghost" onclick="saveChat()">Save</div>
    <button class="btn" onclick="openTips()">Tips</button>
  </div>
</div>

<!-- MAIN -->
<div class="main">
  <!-- LEFT PANEL -->
  <aside class="panel">
    <h3>About ZoaCare</h3>
    <p>ZoaCare is an intelligent virtual vet assistant that helps triage symptoms and offers care guidance for any pet. Use it as a first step — not a replacement for a veterinary professional.</p>

    <div class="meta-list">
      <div class="meta-item">
        <div style="width:12px;height:12px;border-radius:999px;background:var(--accent);margin-top:6px"></div>
        <div>
          <div style="font-weight:700;color:#2b5460">Always available</div>
          <div style="font-size:13px;color:var(--muted)">Get instant guidance any time</div>
        </div>
      </div>

      <div class="meta-item">
        <div style="width:12px;height:12px;border-radius:999px;background:#f1c67b;margin-top:6px"></div>
        <div>
          <div style="font-weight:700;color:#2b5460">Trusted patterns</div>
          <div style="font-size:13px;color:var(--muted)">Answers built from veterinary knowledge patterns</div>
        </div>
      </div>
    </div>

    <div style="margin-top:16px;font-size:13px;color:var(--muted)">
      <div style="font-weight:700;margin-bottom:6px">Creators</div>
      <div>Anika Johari</div>
      <div>Aanya Johorey</div>
    </div>
  </aside>

  <!-- CENTER CHAT -->
  <section class="chat-shell" aria-label="Chat area">
    <div class="chat-top">
      <div class="chat-title">
        <div class="t">ZoaCare Assistant</div>
        <div class="s">Ask about symptoms, care, diet and behavior for any pet</div>
      </div>
      <div style="display:flex;gap:12px;align-items:center">
        <div style="font-size:13px;color:var(--muted)">Model: gpt 4o mini</div>
      </div>
    </div>

    <div id="messages" class="messages" role="log" aria-live="polite"></div>

    <div class="composer">
      <textarea id="input" placeholder="Describe your pet's symptom, duration, and any changes you noticed"></textarea>

      <div style="display:flex;flex-direction:column;align-items:flex-end;gap:10px">
        <div class="chips" role="list">
          <div class="chip" onclick="quick('My pet is vomiting')">Vomiting</div>
          <div class="chip" onclick="quick('My pet has diarrhea')">Diarrhea</div>
          <div class="chip" onclick="quick('My pet is not eating')">Not eating</div>
          <div class="chip" onclick="quick('My pet is limping')">Limping</div>
        </div>
        <div style="display:flex;gap:8px">
          <button class="btn" onclick="send()">Send</button>
        </div>
      </div>
    </div>
  </section>

  <!-- RIGHT PANEL -->
  <aside class="panel">
    <h3>How this works</h3>
    <p>Enter symptoms and context. The AI analyzes the text and suggests likely causes and next steps. For emergencies contact a local veterinary clinic immediately.</p>

    <div style="margin-top:12px">
      <div style="font-weight:700;color:#2b5460;margin-bottom:8px">Quick tips</div>
      <p style="font-size:13px;color:var(--muted);margin:0 0 10px 0">Be specific: age, recent diet changes, medications, onset time and behavior changes help produce better guidance.</p>

      <div style="font-weight:700;color:#2b5460;margin-top:10px">Privacy</div>
      <p style="font-size:13px;color:var(--muted);margin:6px 0 0 0">Do not share private personal IDs or payment information here.</p>
    </div>
  </aside>
</div>

<div class="footer">© ZoaCare 2025 — Created by Anika Johari and Aanya Johorey</div>

<script>
/* Utilities */
function now(){ const d=new Date(); return d.toLocaleTimeString([], {hour:'2-digit', minute:'2-digit'}); }

/* Message append and scroll handling */
const messages = document.getElementById('messages');
let typingNode = null;

function appendMessage(text, who, ts){
  const row = document.createElement('div');
  row.className = 'row ' + (who === 'user' ? 'user' : 'bot');

  const avatar = document.createElement('div');
  avatar.className = 'avatar ' + (who === 'user' ? 'user' : 'bot');
  avatar.innerText = who === 'user' ? 'U' : 'Z';

  const wrap = document.createElement('div');
  wrap.style.display = 'flex'; wrap.style.flexDirection = 'column'; wrap.style.alignItems = who === 'user' ? 'flex-end' : 'flex-start';

  const bubble = document.createElement('div');
  bubble.className = 'bubble ' + (who === 'user' ? 'user' : 'bot');
  bubble.innerText = text;

  const tsEl = document.createElement('div');
  tsEl.className = 'ts';
  tsEl.innerText = ts || now();

  wrap.appendChild(bubble);
  wrap.appendChild(tsEl);

  if(who === 'user'){
    row.appendChild(wrap);
    row.appendChild(avatar);
  } else {
    row.appendChild(avatar);
    row.appendChild(wrap);
  }

  messages.appendChild(row);
  requestAnimationFrame(()=> messages.scrollTop = messages.scrollHeight);
}

/* Typing indicator */
function showTyping(){
  if(typingNode) return;
  typingNode = document.createElement('div');
  typingNode.className = 'row bot';
  const avatar = document.createElement('div'); avatar.className = 'avatar bot'; avatar.innerText = 'Z';
  const wrap = document.createElement('div'); wrap.style.display='flex'; wrap.style.flexDirection='column'; wrap.style.alignItems='flex-start';
  const typing = document.createElement('div'); typing.className='typing';
  const d1=document.createElement('div'); d1.className='dot';
  const d2=document.createElement('div'); d2.className='dot';
  const d3=document.createElement('div'); d3.className='dot';
  typing.appendChild(d1); typing.appendChild(d2); typing.appendChild(d3);
  const meta = document.createElement('div'); meta.className='ts'; meta.innerText='';
  wrap.appendChild(typing); wrap.appendChild(meta);
  typingNode.appendChild(avatar); typingNode.appendChild(wrap);
  messages.appendChild(typingNode);
  requestAnimationFrame(()=> messages.scrollTop = messages.scrollHeight);
}
function hideTyping(){
  if(typingNode){ typingNode.remove(); typingNode = null; }
}

/* Quick chips */
function quick(text){
  document.getElementById('input').value = text;
  send();
}

/* New chat */
function newChat(){
  messages.innerHTML = '';
  addWelcome();
}

/* Save chat (simple UI feedback) */
function saveChat(){
  const b = document.querySelector('.btn');
  b.innerText = 'Saved';
  setTimeout(()=> b.innerText = 'Send', 1100);
}

/* open tips (placeholder) */
function openTips(){ alert('Pro tip: include duration, appetite change, and any medication.'); }

/* send to backend */
async function send(){
  const input = document.getElementById('input');
  const text = input.value.trim();
  if(!text) return;
  appendMessage(text, 'user', now());
  input.value = '';
  showTyping();

  try{
    const res = await fetch('/chat', {
      method:'POST',
      headers:{'Content-Type':'application/json'},
      body: JSON.stringify({message: text})
    });
    const data = await res.json();
    hideTyping();
    if(data && data.reply){
      appendMessage(data.reply, 'bot', now());
    } else {
      appendMessage('Sorry, something went wrong', 'bot', now());
    }
  } catch(e){
    hideTyping();
    appendMessage('Request failed: ' + e.message, 'bot', now());
  }
}

/* welcome */
function addWelcome(){
  appendMessage("Hello, I'm ZoaCare assistant. Tell me about your pet and I’ll help with guidance and next steps.", 'bot', now());
}

/* enter to send */
document.addEventListener('keydown', function(e){
  const input = document.getElementById('input');
  if(e.key === 'Enter' && !e.shiftKey && document.activeElement === input){
    e.preventDefault();
    send();
  }
});

/* init */
window.addEventListener('load', ()=>{
  addWelcome();
  // ensure scroll on load
  requestAnimationFrame(()=> messages.scrollTop = messages.scrollHeight);
});
</script>

</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML)

@app.route("/chat", methods=["POST"])
def chat():
    payload = request.get_json() or {}
    user_msg = payload.get("message", "").strip()
    if not user_msg:
        return jsonify({"reply": "Please type a message"})

    body = {
        "model": MODEL,
        "messages": [{"role": "user", "content": user_msg}]
    }
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }

    try:
        r = requests.post(OPENROUTER_URL, json=body, headers=headers, timeout=30)
    except requests.RequestException as e:
        return jsonify({"reply": f"Request failed: {str(e)}"})

    try:
        data = r.json()
        reply = ""
        if isinstance(data, dict):
            if data.get("choices"):
                first = data["choices"][0]
                if isinstance(first.get("message"), dict):
                    reply = first["message"].get("content", "")
                elif isinstance(first.get("text"), str):
                    reply = first.get("text", "")
            if not reply:
                reply = data.get("output") or data.get("result") or ""
        if not reply:
            reply = str(data)
    except Exception:
        reply = r.text or "Unknown response from server"

    return jsonify({"reply": reply})

if __name__ == "__main__":
    app.run(debug=True)
