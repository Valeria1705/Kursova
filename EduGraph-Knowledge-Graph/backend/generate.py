import random
import pandas as pd
from .catalog import *

def generate():
    rng=random.Random(SEED)
    for stem,cls,n,label in TABLES:
        rows=[]
        for i in range(n):
            title=f"{label} {i+1:03}"
            if cls in ("EducationalProgram","Course","Competency","Skill","Project","LearningResource","Department"):
                title=f"{label} · {TOPICS[i%5]} {i//5+1}"
            rows.append({"id":uid(cls,i),"label":title})
        rows.append(rows[-1].copy())
        rows[0]["label"]=" "+rows[0]["label"]+" "
        rows[0]["id"]=rows[0]["id"].lower().replace("-","_")
        rows.append({"id":"","label":"Без коду"})
        if stem in ("competencies","skills","learning_resources","projects"): dump(BRONZE/(stem+".json"),rows)
        else: pd.DataFrame(rows).to_csv(BRONZE/(stem+".csv"),index=False)
    links=[]
    def edge(rel,i,j):
        a,b,_=REL[rel]
        links.append((uid(a,i),rel,uid(b,j)))
    for i in range(200):
        edge("studiesAt",i,0)
        edge("belongsToGroup",i,i%8)
        theme=(i%8)%5
        inside=list(range(theme,40,5))
        outside=[x for x in range(40) if x%5!=theme]
        enrolled=rng.sample(inside,5)+rng.sample(outside,1)
        interested=rng.sample([x for x in outside if x not in enrolled],4)
        for rel,items in [("enrolledIn",enrolled),("interestedIn",interested)]:
            for j in items: edge(rel,i,j)
        edge("completesProject",i,i%100)
    for i in range(8): edge("followsProgram",i,i%5)
    for i in range(100): edge("relatedTo",i,i%40)
    for i in range(25): edge("belongsToDepartment",i,i%5)
    for i in range(40):
        edge("teaches",i%25,i)
        edge("includesCourse",i%5,i)
        edge("assesses",i,i)
        edge("hasCompetency",i,i)
        if i>=5: edge("hasPrerequisite",i,i-5)
        for k in range(2):
            edge("usesResource",i,i+40*k)
            edge("developsSkill",i,(i+5*k)%60)
            edge("requiresSkill",i,(i+15+5*k)%60)
    links.extend([links[0],("STUDENT-999","enrolledIn","COURSE-001")])
    pd.DataFrame(links,columns=["source","relation","target"]).to_csv(BRONZE/"enrollments.csv",index=False)
if __name__=="__main__": generate()

