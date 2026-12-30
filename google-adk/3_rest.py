"""The docs page's own REST way (`adk api_server`, POST /run_sse), and a restart: the server is stopped while the question waits."""
import json, os, subprocess, time, urllib.request, sys
from pathlib import Path
H = Path(__file__).parent; PORT = 18931; B = f"http://127.0.0.1:{PORT}"
def server(case, calls):
    p = subprocess.Popen([str(H/".venv/bin/adk"), "api_server", "--port", str(PORT), "--session_service_uri", f"sqlite:///{H}/s.db", "agents"], cwd=H, env={**os.environ, "STUDY": str(H), "CASE": case, "CALLS": json.dumps(calls)}, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(120):
        try: urllib.request.urlopen(B + "/list-apps"); return p
        except Exception: time.sleep(.5)
def post(path, body):
    r = urllib.request.Request(B + path, json.dumps(body).encode(), {"Content-Type": "application/json"})
    try: return urllib.request.urlopen(r).read().decode()
    except urllib.error.HTTPError as e: return f"HTTP {e.code} {e.read()[:200]}"
def run(app, sid, part): return [json.loads(l[6:]) for l in post("/run_sse", {"app_name": app, "user_id": "user", "session_id": sid, "new_message": {"role": "user", "parts": [part]}}).splitlines() if l.startswith("data: ")]
def ask(app, sid):
    post(f"/apps/{app}/users/user/sessions", {"session_id": sid}); ev = run(app, sid, {"text": "please do it"})
    return [p["functionCall"]["id"] for e in ev for p in (e.get("content") or {}).get("parts", []) if p.get("functionCall", {}).get("name") == "adk_request_confirmation"]
def reply(app, sid, i, resp):
    return [p["functionResponse"]["response"] for e in run(app, sid, {"function_response": {"id": i, "name": "adk_request_confirmation", "response": resp}}) for p in (e.get("content") or {}).get("parts", []) if "functionResponse" in p]
def n(case): p = H / f"counter-{case}.txt"; return p.read_text().splitlines() if p.exists() else []
OFF = [["request_time_off", {"days": 5}]]; R = [["reimburse", {"amount": 5000}]]
for f in H.glob("s.db*"): f.unlink()
for f in H.glob("counter-rest*"): f.unlink()
s = server("rest-docs", OFF); q = ask("study_docs", "s1"); print("[docs b by REST] confirmed=false, approved_days=5 ->", reply("study_docs", "s1", q[0], {"confirmed": False, "payload": {"approved_days": 5}}), "| counter", n("rest-docs"))
s.terminate(); s.wait()
s = server("rest-sample", R); q1, q2 = ask("study_sample", "s2"), ask("study_sample", "s3"); s.terminate(); s.wait(); print("[d] server stopped while two questions wait | counter", n("rest-sample"))
s = server("rest-sample", R); print("[d] new server, plain message ->", [p.get("text") for e in run("study_sample", "s2", {"text": "hello?"}) for p in (e.get("content") or {}).get("parts", [])], "| counter", n("rest-sample"))
print("[d] then no ->", reply("study_sample", "s2", q1[0], {"confirmed": False}), "| counter", n("rest-sample")); print("[d] other session, late yes ->", reply("study_sample", "s3", q2[0], {"confirmed": True}), "| counter", n("rest-sample"))
s.terminate(); s.wait()
