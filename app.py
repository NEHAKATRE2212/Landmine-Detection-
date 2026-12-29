import argparse, threading, time
from flask import Flask, Response, jsonify, request
from hardware import Sim, Pi
from robot import Controller

PAGE = """<!doctype html><meta name=viewport content="width=device-width,initial-scale=1"><title>Survey robot</title>
<style>:root{color-scheme:light dark}body{font:17px system-ui;max-width:640px;margin:auto;padding:16px}
button{font:inherit;padding:16px;margin:4px}img{max-width:100%}pre{white-space:pre-wrap}</style>
<h1>Survey robot</h1><img src=/video alt="Camera feed (needs --camera)"><div id=b></div><pre id=s></pre>
<script>let held='';const send=c=>fetch('/command',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({command:c})});
for(const c of ['forward','left','stop','right','backward']){const e=document.createElement('button');e.textContent=c;
e.onclick=()=>{held=c=='stop'?'':c;send(c)};b.append(e)}
const R=window.SpeechRecognition||window.webkitSpeechRecognition;if(R){const v=document.createElement('button');v.textContent='voice command';
v.onclick=()=>{const r=new R();r.onresult=e=>{held='';send(e.results[0][0].transcript)};r.start()};b.append(v)}
setInterval(()=>{if(held)send(held)},800);
setInterval(async()=>{const d=await(await fetch('/status')).json();if(d.alert)held='';s.textContent=JSON.stringify(d,null,2)},500)</script>"""

def create_app(ctrl, camera=False):
    app = Flask(__name__); state = {}
    def loop():
        while True:
            try: state.update(ctrl.step())
            except Exception as e:
                ctrl.hw.drive("stop"); state["alert"] = f"Sensor fault: {e}"
            time.sleep(0.1)
    threading.Thread(target=loop, daemon=True).start()
    @app.get("/")
    def index(): return PAGE
    @app.get("/status")
    def status(): return jsonify(state)
    @app.post("/command")
    def command():
        ok = ctrl.command(str((request.get_json(silent=True) or {}).get("command", "")))
        return jsonify(accepted=ok), 200 if ok else 409
    @app.get("/video")
    def video():
        if not camera: return "Camera off", 404
        import cv2
        def frames():
            cam = cv2.VideoCapture(0)
            try:
                while True:
                    ok, img = cam.read()
                    if not ok: break
                    jpg = cv2.imencode(".jpg", img)[1].tobytes()
                    yield b"--f\r\nContent-Type: image/jpeg\r\n\r\n" + jpg + b"\r\n"
            finally: cam.release()
        return Response(frames(), mimetype="multipart/x-mixed-replace; boundary=f")
    return app

if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--pi", action="store_true"); p.add_argument("--camera", action="store_true")
    a = p.parse_args()
    create_app(Controller(Pi() if a.pi else Sim()), a.camera).run(host="0.0.0.0" if a.pi else "127.0.0.1", port=5001)
