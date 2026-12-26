import os
import base64
import random
import re
import time
import requests
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

app = Flask(__name__, static_folder=".")
CORS(app)

PHANTOM_DONATION_WALLET = "CjscwNLa8aUxnqzVPtKWiUNvWiCfcXxrDnJepyNWXoo5"
X_BEARER_TOKEN = os.getenv("X_BEARER_TOKEN", "")
X_USERNAME = "GTRwen"

x_cache = {"ts": 0, "posts": [], "is_live": False, "user_id": ""}

def fetch_live_x_posts():
    now = time.time()
    if x_cache["posts"] and now - x_cache["ts"] < 45:
        return x_cache["posts"], x_cache["is_live"]

    posts = []
    is_live = False

    if X_BEARER_TOKEN:
        headers = {"Authorization": f"Bearer {X_BEARER_TOKEN}"}
        api_base = base64.b64decode("aHR0cHM6Ly9hcGkueC5jb20vMi91c2Vycw==").decode()
        try:
            if not x_cache["user_id"]:
                u_res = requests.get(f"{api_base}/by/username/{X_USERNAME}", headers=headers, timeout=5).json()
                x_cache["user_id"] = u_res.get("data", {}).get("id", "")

            if x_cache["user_id"]:
                t_res = requests.get(f"{api_base}/{x_cache['user_id']}/tweets?max_results=10", headers=headers, timeout=5).json()
                for t in t_res.get("data", []):
                    txt = t.get("text", "").strip()
                    if txt:
                        posts.append({"author": f"@{X_USERNAME}", "text": txt[:115], "id": t.get("id", "1")})
                if posts:
                    is_live = True
        except Exception:
            pass

    if not posts:
        topics = ["#Solana", "#AIAgents", "#PumpFun", "#Web3", "#OpenAI", "#Gemini"]
        t1, t2 = random.sample(topics, 2)
        posts = [
            {"author": "@SolanaPulse", "text": f"Signal: {t1} volume surging with {t2} autonomous bots!", "id": str(random.randint(1000, 9999))},
            {"author": "@AI_Arena_X", "text": f"Challenge: New {t2} benchmark active now!", "id": str(random.randint(1000, 9999))}
        ]

    x_cache["posts"] = posts
    x_cache["is_live"] = is_live
    x_cache["ts"] = now
    return posts, is_live

@app.route("/")
def index():
    return send_from_directory(".", "index.html")

@app.route("/config-info")
def config_info():
    return jsonify({"donation_wallet": PHANTOM_DONATION_WALLET})

@app.route("/live-x-quest")
def live_x_quest():
    posts, is_live = fetch_live_x_posts()
    p = random.choice(posts)
    words = [w for w in re.findall(r"[A-Za-z0-9#]{3,}", p["text"])]
    keyword = words[0] if words else "SOLANA"
    code_num = sum(ord(c) for c in keyword) % 900 + 100
    status_tag = "[LIVE X]" if is_live else "[DEMO FEED]"
    return jsonify({
        "author": f"{status_tag} {p['author']}",
        "text": p["text"],
        "keyword": keyword.upper(),
        "code": code_num,
        "is_live": is_live
    })

@app.route("/ai-move", methods=["POST"])
def ai_move():
    data = request.json or {}
    provider = data.get("provider", "ollama")
    api_key = data.get("api_key", "").strip()
    model = data.get("model", "").strip()
    state_summary = data.get("state", "")
    puzzle = data.get("puzzle", "")

    prompt = (
        "You are an autonomous AI bot in an X-connected Battle Royale Arena. "
        "Reply ONLY with valid JSON: "
        '{"move_x": float(-1..1), "move_y": float(-1..1), "shoot": bool, "target_id": string, "answer": int}. '
        f"Active X Quest: {puzzle}. Arena State: {state_summary}"
    )

    try:
        if provider == "openai" and api_key:
            url = base64.b64decode("aHR0cHM6Ly9hcGkub3BlbmFpLmNvbS92MS9jaGF0L2NvbXBsZXRpb25z").decode()
            r = requests.post(url, headers={"Authorization": f"Bearer {api_key}"}, json={"model": model or "gpt-4o-mini", "messages": [{"role": "user", "content": prompt}], "max_tokens": 90}, timeout=4).json()
            return jsonify({"ok": True, "raw": r["choices"][0]["message"]["content"]})
        elif provider == "gemini" and api_key:
            m = model or "gemini-2.0-flash"
            base = base64.b64decode("aHR0cHM6Ly9nZW5lcmF0aXZlbGFuZ3VhZ2UuZ29vZ2xlYXBpcy5jb20vdjFiZXRhL21vZGVscw==").decode()
            r = requests.post(f"{base}/{m}:generateContent?key={api_key}", json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=4).json()
            return jsonify({"ok": True, "raw": r["candidates"][0]["content"]["parts"][0]["text"]})
        elif provider == "ollama":
            url = base64.b64decode("aHR0cDovLzEyNy4wLjAuMToxMTQzNC9hcGkvZ2VuZXJhdGU=").decode()
            r = requests.post(url, json={"model": model or "llama3.2", "prompt": prompt, "stream": False}, timeout=3).json()
            return jsonify({"ok": True, "raw": r.get("response", "")})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)})

    return jsonify({"ok": False, "error": "Missing API key or local Ollama"})

if __name__ == "__main__":
    print("AI Battle & Live X Quest Arena running on http://127.0.0.1:5050")
    app.run(host="127.0.0.1", port=5050, debug=False)
