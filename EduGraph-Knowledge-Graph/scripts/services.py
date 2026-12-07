"""Manage only the local services launched by this checkout."""
import sys, os, json, subprocess, socket, time, urllib.request, shutil
from pathlib import Path
import psutil
from registry_paths import relocate
ROOT=Path(__file__).resolve().parents[1]
state=ROOT/"reports/services.local.json"
def owned(item):
    try:
        p=psutil.Process(item["pid"])
        return p if abs(p.create_time()-item["created"])<.05 else None
    except psutil.NoSuchProcess:return None
def stop(records):
    for item in records:
        p=owned(item)
        if p:
            family=list(reversed(p.children(recursive=True)))+[p]
            for child in family:
                try:child.terminate()
                except psutil.NoSuchProcess:pass
            _,alive=psutil.wait_procs(family,timeout=5)
            for child in alive:child.kill()
            psutil.wait_procs(alive,timeout=3)
def main():
    records=json.loads(state.read_text()) if state.exists() else []
    if sys.argv[1]=="stop":
        stop(records);state.unlink(missing_ok=True);return
    relocate(ROOT/"mlflow.db",ROOT)
    tasks=[("backend",8000,[sys.executable,"-m","uvicorn","backend.app:app","--host","127.0.0.1","--port","8000"],"/docs"),
           ("mlflow",5000,[sys.executable,"-m","mlflow","server","--backend-store-uri","sqlite:///mlflow.db","--host","127.0.0.1","--port","5000","--workers","1"],"/health"),
           ("frontend",5173,[shutil.which("node"),"frontend/node_modules/vite/bin/vite.js","frontend","--config","frontend/vite.config.js"],"/")]
    for name,port,args,endpoint in tasks:
        if any(item["name"]==name and owned(item) for item in records):continue
        with socket.socket() as probe:probe.bind(("127.0.0.1",port))
        log=(ROOT/f"reports/{name}.local.log").open("w")
        p=subprocess.Popen(args,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW if os.name=="nt" else 0)
        records.append(dict(name=name,pid=p.pid,created=psutil.Process(p.pid).create_time()))
        state.write_text(json.dumps(records))
    for name,port,args,endpoint in tasks:
        for _ in range(100):
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{port}{endpoint}",timeout=2) as r:
                    if r.status==200:break
            except OSError:time.sleep(1)
        else:raise RuntimeError(f"{name}: see reports/{name}.local.log")
        print(name,port)
if __name__=="__main__": main()


