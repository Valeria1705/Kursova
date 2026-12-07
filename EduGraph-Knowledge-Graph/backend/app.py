from contextlib import contextmanager
from functools import lru_cache
from io import BytesIO
from threading import RLock
import json,time
import numpy as np
import pandas as pd
import joblib
from fastapi import FastAPI,HTTPException,UploadFile
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from rdflib import Graph
from .catalog import *
from .queries import checked,PREFIX,SAMPLES
from .pipeline import pipeline
from ml.train import features

app=FastAPI(title="EduGraph",version="1.0")
app.add_middleware(CORSMiddleware,allow_origins=["http://localhost:5173","http://127.0.0.1:5173"],allow_methods=["GET","POST"],allow_headers=["Content-Type"])
lock=RLock()
@lru_cache
def rdf():return Graph().parse(GOLD/"graph.ttl")
@lru_cache
def bundle():return joblib.load(ROOT/"models/inference.joblib")
@app.get("/api/data")
def data():
    with lock:return {**read(GOLD/"snapshot.json"),"metrics":read(GOLD/"metrics.json"),"queries":{k:PREFIX+v for k,v in SAMPLES.items()},"history":(ROOT/"reports/etl.jsonl").read_text().splitlines()[-10:]}
@app.get("/api/pca")
def pca():return read(GOLD/"pca.json")
@app.get("/api/file/{key}")
def download(key:str):
    files={"owl":ONT/"edugraph.owl","ttl":ONT/"edugraph.ttl","shapes":ONT/"shapes.ttl","embeddings":GOLD/"embeddings.csv","cypher":ONT/"queries.cypher"}
    if key not in files:raise HTTPException(404)
    return FileResponse(files[key],filename=files[key].name)
class Query(BaseModel):text:str
@app.post("/api/query")
def query(q:Query):
    try:
        start=time.perf_counter()
        with lock:
            result=rdf().query(checked(q.text))
            from itertools import islice
            rows=[[str(x or "") for x in row] for row in islice(result,500)]
        return {"columns":[str(v) for v in result.vars],"rows":rows,"ms":round((time.perf_counter()-start)*1000,1)}
    except Exception as e:raise HTTPException(400,str(e))
@app.post("/api/etl")
def etl():
    with lock:
        s=pipeline();rdf.cache_clear();return s["quality"]
@app.post("/api/upload")
async def upload(file:UploadFile,apply:bool=False):
    allowed={p.name:p for p in BRONZE.iterdir() if p.suffix in (".csv",".json")}
    if file.filename not in allowed:raise HTTPException(400,"Оберіть файл з назвою джерела Bronze")
    payload=await file.read(2_000_001)
    if len(payload)>2_000_000:raise HTTPException(413,"Максимум 2 МБ")
    path=allowed[file.filename]
    try:
        frame=pd.read_csv(BytesIO(payload),dtype=str,keep_default_na=False) if path.suffix==".csv" else pd.DataFrame(json.loads(payload.decode("utf-8-sig")))
        fields=["source","relation","target"] if path.stem=="enrollments" else ["id","label"]
        if set(frame.columns)!=set(fields) or not all(isinstance(x,str) for x in frame.to_numpy().flat):raise ValueError("Перевірте структуру колонок: "+", ".join(fields))
        if apply:
            with lock:
                old=path.read_bytes();path.write_bytes(payload)
                try:pipeline()
                except Exception:
                    path.write_bytes(old);pipeline();raise
                finally:rdf.cache_clear()
        return {"rows":frame.head(10).to_dict("records"),"count":len(frame),"duplicates":int(frame.duplicated().sum()),"missing":int(frame.eq("").sum().sum())}
    except Exception as e:raise HTTPException(400,str(e))
@app.get("/api/similar")
def similar(node:str):
    v=bundle()["vectors"]
    if node not in v:raise HTTPException(404,"Немає вектора")
    score=lambda x:float(np.dot(v[node],v[x])/(np.linalg.norm(v[node])*np.linalg.norm(v[x])))
    return sorted(((x,score(x)) for x in v if x!=node),key=lambda p:-p[1])[:10]
@app.get("/api/predict")
def predict(source:str,target:str):
    b=bundle();v=b["vectors"]
    if source not in v or target not in v or not source.startswith("STUDENT-") or not target.startswith("COURSE-"):raise HTTPException(400,"Потрібна пара студент — дисципліна з навчального знімка")
    x=[features(v,source,target)]
    return {"probabilities":dict(zip(b["model"].classes_,b["model"].predict_proba(x)[0])),"existence":float(b["existence"].predict_proba(x)[0,1])}

