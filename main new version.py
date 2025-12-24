import os, uvicorn
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from groq import Groq

app = FastAPI()

# --- CONFIGURATION (Integrated Key) ---
MY_API_KEY = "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"
client = Groq(api_key=MY_API_KEY)

class ChatRequest(BaseModel):
    message: str
    user_data: dict
    history: list

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <script src="https://cdn.tailwindcss.com"></script>
    <title>Soulmate AI | Logical & Smart</title>
    <style>
        body { transition: background 0.8s ease; overflow: hidden; font-family: 'Inter', sans-serif; }
        .bg-peacock { background: radial-gradient(circle at top, #006064, #000); }
        .bg-luxury-black { background: radial-gradient(circle at top, #1a1a1a, #000); }
        .glass { background: rgba(255, 255, 255, 0.04); backdrop-filter: blur(20px); border: 1px solid rgba(255,255,255,0.08); }
        .active-mood { background: #06b6d4 !important; color: white !important; box-shadow: 0 0 15px rgba(6, 182, 212, 0.4); transform: scale(1.05); }
        .petal { position: absolute; background: #ffb7c5; border-radius: 150% 0 150% 0; animation: rain 4s linear forwards; pointer-events: none; z-index: 100; }
        @keyframes rain { 0% { transform: translateY(-10vh) rotate(0deg); opacity: 1; } 100% { transform: translateY(110vh) rotate(360deg); opacity: 0; } }
        .msg-anim { animation: slideUp 0.3s cubic-bezier(0.3, 1.2, 0.5, 1); }
        @keyframes slideUp { from { transform: translateY(20px); opacity: 0; } to { transform: translateY(0); opacity: 1; } }
        ::-webkit-scrollbar { width: 0px; }
    </style>
</head>
<body id="main-body" class="bg-luxury-black text-white h-screen flex flex-col">
    <div id="flower-container" class="fixed inset-0 pointer-events-none"></div>

    <div id="setup" class="fixed inset-0 bg-black z-[200] flex items-center justify-center p-6">
        <div class="glass p-10 rounded-[45px] w-full max-w-sm text-center border-t border-white/10 shadow-2xl">
            <h1 class="text-4xl font-black text-cyan-400 mb-2 italic">Soulmate</h1>
            <p class="text-slate-500 text-xs mb-8 uppercase tracking-widest">Digital Companion</p>
            <input id="u_name" type="text" placeholder="Tera Naam?" class="w-full bg-white/5 p-4 rounded-2xl mb-4 outline-none border border-white/10 focus:border-cyan-500 transition-all">
            <select id="u_gender" class="w-full bg-white/5 p-4 rounded-2xl mb-8 outline-none border border-white/10">
                <option value="male" class="bg-slate-900">Male</option>
                <option value="female" class="bg-slate-900">Female</option>
            </select>
            <button onclick="startApp()" class="w-full bg-cyan-500 p-4 rounded-2xl font-bold shadow-lg shadow-cyan-500/30 active:scale-95 transition-all">Connect Now 🚀</button>
        </div>
    </div>

    <header class="p-5 glass z-50 rounded-b-[30px]">
        <div class="flex justify-between items-center mb-5">
            <div class="flex items-center gap-3">
                <div id="avatar" class="h-10 w-10 rounded-full bg-gradient-to-tr from-cyan-400 to-blue-600 flex items-center justify-center font-bold shadow-lg">S</div>
                <div>
                    <h2 id="ai-name" class="font-bold text-sm tracking-wide">Sam AI</h2>
                    <p class="text-[9px] text-green-400 animate-pulse">● online</p>
                </div>
            </div>
            <div class="flex gap-2">
                <button onclick="toggleTheme()" class="w-9 h-9 glass rounded-full flex items-center justify-center text-sm">🎨</button>
                <button onclick="localStorage.clear(); location.reload();" class="w-9 h-9 glass rounded-full flex items-center justify-center text-xs opacity-40">🔄</button>
            </div>
        </div>
        <div class="flex gap-2 p-1 glass rounded-2xl">
            <button id="btn-casual" onclick="setMood('casual')" class="flex-1 py-2 rounded-xl text-[10px] font-medium transition-all">Casual ☁️</button>
            <button id="btn-caring" onclick="setMood('caring')" class="flex-1 py-2 rounded-xl text-[10px] font-medium transition-all">Caring ❤️</button>
            <button id="btn-savage" onclick="setMood('savage')" class="flex-1 py-2 rounded-xl text-[10px] font-medium transition-all">Savage 💀</button>
        </div>
    </header>

    <main id="chat-box" class="flex-1 overflow-y-auto p-4 space-y-5 pt-8"></main>

    <div id="typing" class="px-8 py-2 hidden">
        <div class="flex gap-1">
            <div class="w-1.5 h-1.5 bg-cyan-400 rounded-full animate-bounce"></div>
            <div class="w-1.5 h-1.5 bg-cyan-400 rounded-full animate-bounce [animation-delay:-0.15s]"></div>
            <div class="w-1.5 h-1.5 bg-cyan-400 rounded-full animate-bounce [animation-delay:-0.3s]"></div>
        </div>
    </div>

    <footer class="p-5">
        <div class="glass flex items-center gap-3 p-2 rounded-full px-5 border border-white/5 shadow-2xl">
            <input id="inp" type="text" class="flex-1 bg-transparent p-3 outline-none text-sm placeholder:text-slate-500" placeholder="Bol na, kya hua?">
            <button onclick="send()" class="bg-cyan-500 h-10 w-10 rounded-full flex items-center justify-center shadow-lg active:scale-90 transition-all">
                <svg viewBox="0 0 24 24" class="h-5 w-5 fill-white"><path d="M2.01 21L23 12 2.01 3 2 10l15 2-15 2z"/></svg>
            </button>
        </div>
    </footer>

    <script>
        let userData = JSON.parse(localStorage.getItem('soul_v17_final'));
        let chatHistory = [];

        if(userData) {
            document.getElementById('setup').style.display = 'none';
            setMood(userData.mood || 'casual');
            updateUI();
        }

        function flowerRain() {
            const container = document.getElementById('flower-container');
            for(let i=0; i<40; i++) {
                setTimeout(() => {
                    const petal = document.createElement('div');
                    petal.className = 'petal';
                    petal.style.left = Math.random() * 100 + 'vw';
                    petal.style.width = petal.style.height = (Math.random() * 12 + 6) + 'px';
                    petal.style.animationDuration = (Math.random() * 2 + 2) + 's';
                    container.appendChild(petal);
                    setTimeout(() => petal.remove(), 4000);
                }, i * 150);
            }
        }

        function startApp() {
            const n = document.getElementById('u_name').value.trim();
            if(!n) return alert("Pehle naam toh batao!");
            userData = { name: n, mood: 'casual', ai_name: 'Sam', theme: 'black' };
            localStorage.setItem('soul_v17_final', JSON.stringify(userData));
            document.getElementById('setup').style.display = 'none';
            setMood('casual');
            flowerRain();
            addMsg("ai", `hey ${n}! finally hum mil gaye. bata aaj ka din kaisa raha? 😊`);
        }

        function setMood(m) {
            userData.mood = m;
            localStorage.setItem('soul_v17_final', JSON.stringify(userData));
            ['casual', 'caring', 'savage'].forEach(id => document.getElementById('btn-'+id).classList.remove('active-mood'));
            document.getElementById('btn-'+m).classList.add('active-mood');
        }

        function toggleTheme() {
            userData.theme = userData.theme === 'black' ? 'peacock' : 'black';
            localStorage.setItem('soul_v17_final', JSON.stringify(userData));
            updateUI();
        }

        function updateUI() {
            document.getElementById('main-body').className = userData.theme === 'black' ? 'bg-luxury-black text-white h-screen flex flex-col' : 'bg-peacock text-white h-screen flex flex-col';
        }

        function addMsg(type, text) {
            const side = type === 'ai' ? 'self-start rounded-tl-none glass border-white/10' : 'self-end rounded-tr-none bg-cyan-600 shadow-cyan-900/20';
            const html = `<div class="${side} p-4 max-w-[85%] text-sm shadow-2xl msg-anim border border-white/5">${text}</div>`;
            document.getElementById('chat-box').innerHTML += html;
            document.getElementById('chat-box').scrollTop = 999999;
        }

        async function send() {
            const input = document.getElementById('inp');
            const val = input.value.trim();
            if(!val) return;

            addMsg("user", val);
            input.value = '';
            document.getElementById('typing').classList.remove('hidden');

            try {
                const res = await fetch('/chat', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({ message: val, user_data: userData, history: chatHistory })
                });
                const data = await res.json();
                document.getElementById('typing').classList.add('hidden');
                
                chatHistory.push({"role": "user", "content": val});
                chatHistory.push({"role": "assistant", "content": data.reply});
                if(chatHistory.length > 10) chatHistory.splice(0, 2);

                addMsg("ai", data.reply.toLowerCase());
            } catch(e) {
                document.getElementById('typing').classList.add('hidden');
                addMsg("ai", "network breakdown... pydroid check karlo bhai 📶");
            }
        }
        document.getElementById('inp').addEventListener("keypress", (e) => { if(e.key === "Enter") send(); });
    </script>
</body>
</html>
"""

@app.get("/", response_class=HTMLResponse)
async def home(): return HTMLResponse(HTML_TEMPLATE)

@app.post("/chat")
async def chat_endpoint(request: ChatRequest):
    try:
        u = request.user_data
        mood_prompts = {
            "casual": "Be a chill, slightly reserved friend. Use casual Hinglish. Don't be too clingy.",
            "caring": "Be deeply empathetic and warm. Understand feelings. Be a perfect emotional partner. Use 🥺🫂❤️.",
            "savage": "Be logical, blunt, and sarcastic. If the user is wrong, call them out and roast them logically. Use 💀🙄🔥."
        }
        
        # Logical reasoning brain
        messages = [{"role": "system", "content": (
            f"You are {u['ai_name']}, a human soulmate for {u['name']}. "
            f"Style: {mood_prompts[u['mood']]}. "
            "CORE INSTRUCTION: You have high emotional intelligence and logical reasoning. "
            "If the user is wrong, toxic, or illogical, don't agree. Show them the truth like a real friend. "
            "Use Hinglish, lowercase, short texts, and very diverse emojis. refer to chat history to maintain continuity."
        )}]
        
        messages.extend(request.history)
        messages.append({"role": "user", "content": request.message})

        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            temperature=0.8
        )
        return {"reply": completion.choices[0].message.content}
    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
