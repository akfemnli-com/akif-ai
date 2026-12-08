import os
from flask import Flask, request, jsonify, render_template_string
from google import genai

app = Flask(__name__)

HTML_PAGE = """
<!doctype html>
<html>
<head>
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Akif AI</title>
  <style>
    body { background: #111; color: #fff; font-family: sans-serif; padding: 20px; }
    textarea { width: 100%; height: 120px; padding: 10px; border-radius: 6px; }
    button { background: #2e8b57; color: #fff; border: none; padding: 10px 18px; border-radius: 6px; margin-top: 10px; }
    #out { margin-top: 16px; padding: 12px; background: #222; border-radius: 6px; white-space: pre-wrap; }
  </style>
</head>
<body>
  <h1>Akif AI</h1>
  <textarea id="msg" placeholder="Bir şeyler yaz..."></textarea><br>
  <button onclick="sendMsg()">Gönder</button>
  <div id="out"></div>
  <script>
    async function sendMsg() {
      const msg = document.getElementById("msg").value;
      const out = document.getElementById("out");
      out.textContent = "Gönderiliyor...";
      const res = await fetch("/chat", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({message: msg})
      });
      const data = await res.json();
      out.textContent = data.reply || data.error || "Yanıt alınamadı.";
    }
  </script>
</body>
</html>
"""

@app.get("/")
def index():
    return render_template_string(HTML_PAGE)

@app.post("/chat")
def chat():
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return jsonify({"error": "GEMINI_API_KEY ortam değişkeni tanımlı değil."}), 500

    prompt = (request.get_json(silent=True) or {}).get("message", "").strip()
    if not prompt:
        return jsonify({"error": "Lütfen bir mesaj yaz."}), 400

    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
        )
        return jsonify({"reply": response.text or "Boş yanıt döndü."})
    except Exception as exc:
        return jsonify({"error": f"Hata oluştu: {exc}"}), 500

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
