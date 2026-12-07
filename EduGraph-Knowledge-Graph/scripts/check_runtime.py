"""Exercise the public HTTP entry points and record observed results."""
from pathlib import Path
import json,html
import httpx
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1];out=root/"screenshots"
api="http://127.0.0.1:8000/api/"
c=httpx.Client(timeout=40,trust_env=False)
s=c.get(api+"data").json()
for filename in ["students.csv","skills.json"]:
    p=root/"data/bronze"/filename
    with p.open("rb") as stream:
        answer=c.post(api+"upload",params={"apply":"true"},files={"file":(filename,stream)})
        answer.raise_for_status()
after=c.get(api+"data").json()
assert all(s[k]==after[k] for k in ["nodes","edges","asserted","inferred"])
assert c.get("http://127.0.0.1:5000/health").is_success
registry=c.get("http://127.0.0.1:5000/api/2.0/mlflow/model-versions/get",params={"name":"EduGraph-Relation","version":"1"});registry.raise_for_status()
errors=[]
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel="msedge",headless=True)
    page=browser.new_page(viewport={"width":1920,"height":1080})
    page.on("response",lambda r:errors.append(f"HTTP {r.status}: {r.url}") if r.status>=400 else None)
    page.on("pageerror",lambda e:errors.append(str(e)))
    for name,url,wait in [("24-experiments","http://127.0.0.1:5000/#/experiments/1","Random Forest"),("25-tests",(root/"reports/test-results.html").as_uri(),"18 passed")]:
        if name=="25-tests":
            result=(root/"reports/pytest.txt").read_text(encoding="utf-8-sig")
            (root/"reports/test-results.html").write_text('<meta charset="utf-8"><title>EduGraph · pytest</title><style>body{margin:6%;font:22px Segoe UI;background:#101826;color:#e5edfc}pre{padding:24px;background:#192638;font:20px Consolas}</style><h1>EduGraph · pytest</h1><p>Результат виконання автоматизованих тестів</p><pre>'+html.escape(result)+'</pre>',encoding="utf8")
        page.goto(url);page.wait_for_timeout(1800)
        if name=="24-experiments":
            print(page.locator("body").inner_text()[:1600].encode("ascii","replace"),flush=True)
            for link in page.get_by_text("Training runs",exact=True).all():
                if link.is_visible():link.click();break
        page.get_by_text(wait,exact=False).first.wait_for(timeout=10000);page.wait_for_timeout(500);page.screenshot(path=out/(name+".png"))
    for url in ["http://127.0.0.1:5173","http://127.0.0.1:8000/docs","http://127.0.0.1:5000/#/models/EduGraph-Relation"]:
        page.goto(url);page.wait_for_timeout(700)
    browser.close()
(root/"reports/http-check.json").write_text(json.dumps({"imports":["students.csv","skills.json"],"idempotent":True,"registry":registry.json()["model_version"]["version"],"browser_http_errors":errors},indent=2),encoding="utf8")
with (out/"index.md").open("a",encoding="utf8") as index:
    index.write("\n- [Експеримент EduGraph у MLflow](24-experiments.png)\n- [Фактичний результат pytest](25-tests.png)\n")



