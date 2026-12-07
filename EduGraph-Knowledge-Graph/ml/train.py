import hashlib, random, time
import numpy as np
import pandas as pd
import networkx as nx
import joblib
from gensim.models import Word2Vec
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.decomposition import PCA
from sklearn.metrics import classification_report,confusion_matrix,accuracy_score,f1_score
import mlflow
from backend.catalog import *

PARAMS=dict(dimensions=32,walk_length=20,num_walks=12,p=1.0,q=2.0,seed=SEED)
LABELS=["enrolledIn","interestedIn"]
def stable_hash(s):return int.from_bytes(hashlib.sha256(s.encode()).digest()[:4],"little")
def vectors(graph,dimensions,walk_length,num_walks,p,q,seed):
    rng=random.Random(seed); nodes=sorted(graph); walks=[]
    neighbors={n:sorted(graph[n]) for n in nodes}
    for _ in range(num_walks):
        rng.shuffle(nodes)
        for start in nodes:
            walk=[start]
            while len(walk)<walk_length and neighbors[walk[-1]]:
                choices=neighbors[walk[-1]]
                prev=walk[-2] if len(walk)>1 else None
                weights=[1/p if x==prev else 1 if prev is None or graph.has_edge(prev,x) else 1/q for x in choices]
                walk.append(rng.choices(choices,weights)[0])
            walks.append(walk)
    m=Word2Vec(walks,vector_size=dimensions,window=5,sg=1,min_count=1,workers=1,seed=seed,epochs=5,hashfxn=stable_hash)
    return {n:m.wv[n] for n in sorted(graph)}
def features(v,a,b):
    x,y=v[a],v[b]
    return np.r_[x*y,abs(x-y),x,y,np.dot(x,y)/(np.linalg.norm(x)*np.linalg.norm(y)+1e-12)]
def train(params=None):
    params={**PARAMS,**(params or {})}
    s=read(GOLD/"snapshot.json")
    targets=[e for e in s["edges"] if e[1] in LABELS]
    assert len({(a,b) for a,r,b in targets})==len(targets)
    def split(items,size):
        return train_test_split(items,test_size=size,random_state=SEED,stratify=[e[1] for e in items])
    tr,rest=split(targets,.30);va,te=split(rest,.50)
    hidden={frozenset((a,b)) for a,r,b in va+te}
    graph=nx.Graph();graph.add_nodes_from(n["id"] for n in s["nodes"])
    graph.add_edges_from((a,b) for a,r,b in s["edges"] if frozenset((a,b)) not in hidden)
    assert all(not graph.has_edge(a,b) for a,r,b in va+te)
    v=vectors(graph,**params)
    frame=pd.DataFrame.from_dict(v,orient="index");frame.index.name="id";frame.to_csv(GOLD/"embeddings.csv")
    coords=PCA(n_components=2).fit_transform(frame)
    dump(GOLD/"pca.json",[dict(id=k,x=float(x),y=float(y)) for k,(x,y) in zip(frame.index,coords)])
    dump(GOLD/"split.json",dict(train=tr,validation=va,test=te))
    def xy(rows):return np.array([features(v,a,b) for a,r,b in rows]),[r for a,r,b in rows]
    xt,yt=xy(tr);xv,yv=xy(va);xe,ye=xy(te)
    metrics={}; fitted={}
    for name,model in [("Random Forest",RandomForestClassifier(n_estimators=120,min_samples_leaf=2,random_state=SEED)),("Logistic Regression",make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000,random_state=SEED)))]:
        t=time.perf_counter();model.fit(xt,yt);duration=time.perf_counter()-t
        pred=model.predict(xe); report=classification_report(ye,pred,output_dict=True,zero_division=0)
        metrics[name]=dict(accuracy=accuracy_score(ye,pred),precision=report["macro avg"]["precision"],recall=report["macro avg"]["recall"],macro_f1=report["macro avg"]["f1-score"],weighted_f1=report["weighted avg"]["f1-score"],validation_f1=f1_score(yv,model.predict(xv),average="macro"),seconds=duration,confusion=confusion_matrix(ye,pred,labels=LABELS).tolist(),report=report)
        fitted[name]=model
    best=max(metrics,key=lambda k:metrics[k]["validation_f1"])
    majority=max(set(yt),key=yt.count)
    known={(a,b) for a,r,b in targets}
    absent=[(a["id"],"absent",b["id"]) for a in s["nodes"] if a["type"]=="Student" for b in s["nodes"] if b["type"]=="Course" and (a["id"],b["id"]) not in known]
    rng=random.Random(SEED);rng.shuffle(absent)
    def binary(rows,offset):
        pos=[(a,"present",b) for a,r,b in rows]
        return xy(pos+absent[offset:offset+len(rows)])
    xb,yb=binary(tr,0);xx,yy=binary(te,len(tr)+len(va))
    existence=make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000)).fit(xb,yb)
    result=dict(best=best,params=params,models=metrics,labels=LABELS,baseline_accuracy=yt.count(majority)/len(yt),baseline_test_accuracy=ye.count(majority)/len(ye),baseline_macro_f1=f1_score(ye,[majority]*len(ye),average="macro"),existence_f1=f1_score(yy,existence.predict(xx),average="macro"),split=[len(tr),len(va),len(te)],hidden_pairs=len(hidden))
    joblib.dump(dict(vectors=v,model=fitted[best],existence=existence),ROOT/"models/inference.joblib",compress=3)
    mlflow.set_tracking_uri("sqlite:///mlflow.db");mlflow.set_experiment("EduGraph")
    for name,m in metrics.items():
        with mlflow.start_run(run_name=name) as run:
            mlflow.log_params(params);mlflow.log_metrics({k:z for k,z in m.items() if isinstance(z,float)})
            mlflow.log_dict(m["report"],"classification_report.json");mlflow.log_dict({"labels":LABELS,"matrix":m["confusion"]},"confusion.json")
            mlflow.log_artifact(str(GOLD/"embeddings.csv"))
            path=ROOT/"models"/(name.replace(" ","_")+".joblib");joblib.dump(fitted[name],path);mlflow.log_artifact(str(path))
            if name==best:
                model_info=mlflow.sklearn.log_model(fitted[name],name="classifier",registered_model_name="EduGraph-Relation",input_example=xt[:2],skops_trusted_types=["sklearn.tree._tree.Tree"],pip_requirements=["scikit-learn==1.9.1","skops==0.16.0"])
                result["registry_version"]=str(model_info.registered_model_version)
                result["run_id"]=run.info.run_id
    dump(GOLD/"metrics.json",result)
if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    for name,default in PARAMS.items():
        parser.add_argument("--"+name.replace("_","-"),type=type(default),default=default)
    args=vars(parser.parse_args())
    if any(args[k]<=0 for k in ("dimensions","walk_length","num_walks","p","q")) or args["dimensions"]<2:
        parser.error("Positive parameters and dimensions >= 2 required")
    train(args)



