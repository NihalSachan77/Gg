import os
from functools import wraps
from flask import Flask, Response, jsonify, request

app = Flask(__name__)

PANEL_USER = os.environ.get("PANEL_USER", "admin")
PANEL_PASSWORD = os.environ.get("PANEL_PASSWORD", "")

def require_auth(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not PANEL_PASSWORD:
            return Response(
                "Set PANEL_PASSWORD in Railway Variables before using this panel.",
                status=503,
                mimetype="text/plain",
            )
        auth = request.authorization
        if not auth or auth.username != PANEL_USER or auth.password != PANEL_PASSWORD:
            return Response(
                "Authentication required",
                401,
                {"WWW-Authenticate": 'Basic realm="GuildGlory Read-only Panel"'},
            )
        return fn(*args, **kwargs)
    return wrapper

PAGE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>GuildGlory Status Panel</title>
  <style>
    body{margin:0;padding:24px;background:#0b0f14;color:#e6edf3;font:16px system-ui}
    main{max-width:720px;margin:8vh auto;background:#121821;border:1px solid #263445;
         border-radius:14px;padding:24px}
    h1{color:#00e676;font-size:24px}
    .tag{display:inline-block;padding:5px 10px;border-radius:20px;background:#263445}
    p{line-height:1.6;color:#b9c4d0}
  </style>
</head>
<body><main>
  <h1>GuildGlory Status Panel</h1>
  <span class="tag">Read-only / Engine disabled</span>
  <p>The Railway web service is running. The Android-compiled game engine is not
  loaded by this safe deployment.</p>
  <p>No account creation, bot generation, guild automation, or destructive controls
  are exposed from this panel.</p>
  <p>To confirm service health, use <code>/health</code>.</p>
</main></body></html>"""

@app.get("/health")
def health():
    return jsonify(ok=True, mode="read-only", engine_loaded=False)

@app.get("/")
@require_auth
def index():
    return PAGE

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "8080")))
