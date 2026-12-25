import json
import sys
from flask import Flask, jsonify, request, render_template_string

# Restore stdout/stderr in case android_engine redirects them on import
import app_payload.android_engine as m

if sys.__stdout__ is not None:
    sys.stdout = sys.__stdout__
if sys.__stderr__ is not None:
    sys.stderr = sys.__stderr__

app = Flask(__name__)

HTML_PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>GuildGlory Panel</title>
<style>
  :root {
    --bg: #0b0f14;
    --card: #121821;
    --border: #1f2a37;
    --text: #e6edf3;
    --muted: #8b949e;
    --green: #00e676;
    --blue: #29b6f6;
    --red: #ff5252;
    --yellow: #ffd54f;
  }
  * { box-sizing: border-box; font-family: system-ui, -apple-system, sans-serif; }
  body { margin: 0; padding: 16px; background: var(--bg); color: var(--text); }
  .wrap { max-width: 980px; margin: 0 auto; }
  h1 { margin: 0 0 12px; font-size: 20px; color: var(--green); display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px; }
  .badge { font-size: 12px; padding: 4px 10px; border-radius: 99px; background: #16202b; border: 1px solid var(--border); color: var(--text); }
  .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(290px, 1fr)); gap: 14px; margin-bottom: 14px; }
  .card { background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 14px; }
  .card h2 { margin: 0 0 10px; font-size: 15px; color: var(--blue); }
  label { display: block; font-size: 12px; color: var(--muted); margin: 8px 0 4px; }
  input { width: 100%; padding: 9px 10px; border-radius: 6px; border: 1px solid var(--border); background: #0b0f14; color: var(--text); font-size: 14px; }
  .btns { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 12px; }
  button { cursor: pointer; border: none; border-radius: 6px; padding: 9px 14px; font-weight: 600; font-size: 13px; color: #081014; background: var(--green); }
  button.blue { background: var(--blue); }
  button.yellow { background: var(--yellow); }
  button.red { background: var(--red); color: #fff; }
  button.ghost { background: #1f2a37; color: var(--text); }
  button:active { opacity: 0.85; }
  pre { margin: 0; padding: 10px; background: #070a0e; border: 1px solid var(--border); border-radius: 6px; font-size: 12px; line-height: 1.45; overflow: auto; max-height: 300px; white-space: pre-wrap; word-break: break-word; }
  .stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(110px, 1fr)); gap: 8px; margin-bottom: 10px; }
  .stat { background: #0b0f14; border: 1px solid var(--border); border-radius: 6px; padding: 8px; text-align: center; }
  .stat .k { font-size: 11px; color: var(--muted); }
  .stat .v { font-size: 16px; font-weight: 700; margin-top: 2px; }
  #toast { position: fixed; right: 16px; bottom: 16px; background: #1f2a37; border: 1px solid var(--green); color: var(--text); padding: 10px 14px; border-radius: 8px; font-size: 13px; display: none; z-index: 99; }
</style>
</head>
<body>
<div class="wrap">
  <h1>
    <span>GuildGloryVPS Web Panel</span>
    <span class="badge" id="runState">Loading...</span>
  </h1>

  <div class="card" style="margin-bottom:14px;">
    <div class="stats">
      <div class="stat"><div class="k">Accounts</div><div class="v" id="stAccounts">0</div></div>
      <div class="stat"><div class="k">Online</div><div class="v" id="stOnline">0</div></div>
      <div class="stat"><div class="k">Started</div><div class="v" id="stStarted">0</div></div>
      <div class="stat"><div class="k">Completed</div><div class="v" id="stDone">0</div></div>
      <div class="stat"><div class="k">Groups</div><div class="v" id="stGroups">0</div></div>
      <div class="stat"><div class="k">Region</div><div class="v" id="stRegion">-</div></div>
    </div>
    <div id="lastErr" style="font-size:12px; color:#ff5252; margin-bottom:8px;"></div>
    <div class="btns" style="margin-top:0;">
      <button class="blue" onclick="refreshStatus()">Refresh Status</button>
      <button class="red" onclick="stopEngine()">Stop Engine</button>
      <button class="yellow" onclick="clearLogs()">Clear Logs</button>
      <button class="ghost" onclick="loadAccounts()">View Accounts JSON</button>
      <button class="red" onclick="deleteAllBots()">Delete ALL Bots</button>
    </div>
  </div>

  <div class="grid">
    <div class="card">
      <h2>Start Engine (Guild Match)</h2>
      <label>Guild ID</label>
      <input id="startGuild" placeholder="e.g. 3055487382">
      <label>Region</label>
      <input id="startRegion" value="IND">
      <div class="btns">
        <button onclick="startEngine()">Start Engine</button>
      </div>
    </div>

    <div class="card">
      <h2>Generate Bots (ID Creator)</h2>
      <label>Count</label>
      <input id="genCount" type="number" min="1" value="4">
      <label>Prefix</label>
      <input id="genPrefix" value="Bryan">
      <label>Region</label>
      <input id="genRegion" value="IND">
      <label>Guild ID (Optional)</label>
      <input id="genGuild" placeholder="Leave blank if optional">
      <div class="btns">
        <button class="blue" onclick="generateBots()">Generate Bots</button>
      </div>
    </div>
  </div>

  <div class="card" style="margin-bottom:14px;">
    <h2 style="display:flex; justify-content:space-between; align-items:center;">
      <span>Live Logs (auto-refresh 2s)</span>
      <button class="ghost" style="padding:4px 10px; font-size:11px;" onclick="refreshLogs()">Refresh</button>
    </h2>
    <pre id="logsBox">Loading logs...</pre>
  </div>

  <div class="card">
    <h2>Accounts JSON</h2>
    <pre id="accountsBox">Click "View Accounts JSON" to load.</pre>
  </div>
</div>
<div id="toast"></div>

<script>
function toast(msg) {
  const el = document.getElementById('toast');
  el.textContent = msg;
  el.style.display = 'block';
  clearTimeout(window._t);
  window._t = setTimeout(() => { el.style.display = 'none'; }, 3000);
}

async function api(path, method='GET', body=null) {
  const opts = { method, headers: { 'Content-Type': 'application/json' } };
  if (body) opts.body = JSON.stringify(body);
  const res = await fetch(path, opts);
  return await res.json();
}

async function refreshStatus() {
  try {
    const d = await api('/api/status');
    const st = d.status || {};
    document.getElementById('stAccounts').textContent = d.account_count ?? st.account_count ?? 0;
    document.getElementById('stOnline').textContent = st.online ?? 0;
    document.getElementById('stStarted').textContent = st.matches_started ?? 0;
    document.getElementById('stDone').textContent = st.matches_completed ?? 0;
    document.getElementById('stGroups').textContent = st.groups_created ?? 0;
    document.getElementById('stRegion').textContent = st.region || '-';
    document.getElementById('lastErr').textContent = st.last_error ? ('Last Error: ' + st.last_error) : '';
    const running = !!st.running;
    const busy = !!st.busy;
    document.getElementById('runState').textContent = running ? 'RUNNING' : (busy ? 'BUSY' : 'IDLE');
    document.getElementById('runState').style.color = running ? '#00e676' : (busy ? '#ffd54f' : '#8b949e');
  } catch (e) {
    document.getElementById('runState').textContent = 'API ERROR';
  }
}

async function refreshLogs() {
  try {
    const d = await api('/api/logs');
    const box = document.getElementById('logsBox');
    const items = Array.isArray(d.logs) ? d.logs : (d.logs && d.logs.logs ? d.logs.logs : [d.logs]);
    box.textContent = items.length ? items.map(x => typeof x === 'string' ? x : JSON.stringify(x)).join('\n') : '(No logs yet)';
    box.scrollTop = box.scrollHeight;
  } catch (e) {}
}

async function startEngine() {
  const guild_id = document.getElementById('startGuild').value.trim();
  const region = (document.getElementById('startRegion').value.trim() || 'IND').toUpperCase();
  if (!guild_id) return toast('Guild ID daalo');
  const d = await api('/api/start', 'POST', { guild_id, region });
  toast('start() -> ' + d.ok);
  refreshStatus(); refreshLogs();
}

async function generateBots() {
  const count = parseInt(document.getElementById('genCount').value, 10) || 4;
  const prefix = document.getElementById('genPrefix').value.trim() || 'Suresh';
  const region = (document.getElementById('genRegion').value.trim() || 'IND').toUpperCase();
  const guild_id = document.getElementById('genGuild').value.trim();
  const d = await api('/api/generate', 'POST', { count, prefix, region, guild_id });
  toast('generate() -> ' + d.ok);
  refreshStatus(); refreshLogs();
}

async function stopEngine() {
  const d = await api('/api/stop', 'POST');
  toast('stop() -> ' + d.ok);
  refreshStatus();
}

async function clearLogs() {
  await api('/api/clear_logs', 'POST');
  toast('Logs cleared');
  refreshLogs();
}

async function loadAccounts() {
  const d = await api('/api/accounts');
  document.getElementById('accountsBox').textContent = JSON.stringify(d.accounts, null, 2);
}

async function deleteAllBots() {
  if (!confirm('Saare saved bots delete honge. Confirm karein?')) return;
  const d = await api('/api/delete_all', 'POST');
  toast('delete_all_bots() -> ' + d.ok);
  refreshStatus(); loadAccounts();
}

refreshStatus();
refreshLogs();
setInterval(() => { refreshStatus(); refreshLogs(); }, 2000);
</script>
</body>
</html>
"""


def safe_json(raw):
    try:
        return json.loads(raw)
    except Exception:
        return raw


@app.route("/")
def index():
    return render_template_string(HTML_PAGE)


@app.route("/api/status")
def api_status():
    return jsonify({
        "account_count": m.account_count(),
        "status": safe_json(m.status_json()),
    })


@app.route("/api/logs")
def api_logs():
    return jsonify({"logs": safe_json(m.logs_json())})


@app.route("/api/accounts")
def api_accounts():
    return jsonify({"accounts": safe_json(m.accounts_json())})


@app.route("/api/start", methods=["POST"])
def api_start():
    data = request.get_json(silent=True) or {}
    guild_id = str(data.get("guild_id", "")).strip()
    region = str(data.get("region", "IND")).strip().upper() or "IND"
    if not guild_id:
        return jsonify({"ok": False, "error": "guild_id required"}), 400
    ok = bool(m.start(guild_id=guild_id, region=region))
    return jsonify({"ok": ok})


@app.route("/api/generate", methods=["POST"])
def api_generate():
    data = request.get_json(silent=True) or {}
    try:
        count = int(data.get("count", 4))
    except Exception:
        count = 4
    prefix = str(data.get("prefix", "Suresh")).strip() or "Suresh"
    region = str(data.get("region", "IND")).strip().upper() or "IND"
    guild_id = str(data.get("guild_id", "")).strip()
    ok = bool(m.generate(count=count, prefix=prefix, region=region, guild_id=guild_id))
    return jsonify({"ok": ok})


@app.route("/api/stop", methods=["POST"])
def api_stop():
    return jsonify({"ok": bool(m.stop())})


@app.route("/api/clear_logs", methods=["POST"])
def api_clear_logs():
    m.clear_logs()
    return jsonify({"ok": True})


@app.route("/api/delete_all", methods=["POST"])
def api_delete_all():
    return jsonify({"ok": bool(m.delete_all_bots())})

import os

if __name__ == "__main__":
  port = int(os.environ.get("PORT", 3088))
  app.run(host="0.0.0.0", port=port, debug=False, threaded=True)


