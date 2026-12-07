import time
from datetime import datetime, timezone
import pandas as pd
import networkx as nx
from rdflib import Graph, Namespace, Literal, BNode
from rdflib.namespace import RDF,RDFS,OWL,XSD,SH
from owlrl import DeductiveClosure, OWLRL_Semantics
from pyshacl import validate
from .catalog import *

E=Namespace(BASE)
def normalize(s):
    return s.strip().upper().replace("_","-")
def pipeline():
    start=time.perf_counter()
    nodes={}
    counts={"raw":0,"duplicates":0,"missing":0,"invalid":0,"normalized":0}
    for stem,cls,n,label in TABLES:
        path=next(BRONZE.glob(stem+".*"))
        rows=read(path) if path.suffix==".json" else pd.read_csv(path,dtype=str,keep_default_na=False).to_dict("records")
        clean=[]
        for r in rows:
            counts["raw"]+=1
            key=normalize(r["id"])
            title=r["label"].strip()
            if not key or not title: counts["missing"]+=1; continue
            if key in nodes: counts["duplicates"]+=1; continue
            counts["normalized"]+=int(key!=r["id"] or title!=r["label"])
            nodes[key]={"id":key,"label":title,"type":cls}
            clean.append(nodes[key])
        pd.DataFrame(clean).to_csv(SILVER/(stem+".csv"),index=False)
    edges=set()
    for a,r,b in pd.read_csv(BRONZE/"enrollments.csv",keep_default_na=False).itertuples(index=False,name=None):
        counts["raw"]+=1
        a,b=normalize(a),normalize(b)
        if r not in REL or a not in nodes or b not in nodes or (nodes[a]["type"],nodes[b]["type"])!=REL[r][:2]:
            counts["invalid"]+=1; continue
        if (a,r,b) in edges: counts["duplicates"]+=1
        edges.add((a,r,b))
    edges=sorted(edges)
    pd.DataFrame(edges,columns=["source","relation","target"]).to_csv(SILVER/"relations.csv",index=False)
    g=Graph(); g.bind("edu",E)
    for cls,label in [("Person","Особа")]+[(t[1],t[3]) for t in TABLES]:
        g.add((E[cls],RDF.type,OWL.Class)); g.add((E[cls],RDFS.label,Literal(label,lang="uk")))
    for c in ("Student","Teacher"): g.add((E[c],RDFS.subClassOf,E.Person))
    for r,(a,b,label) in REL.items():
        for p,o in [(RDF.type,OWL.ObjectProperty),(RDFS.domain,E[a]),(RDFS.range,E[b]),(RDFS.label,Literal(label,lang="uk"))]: g.add((E[r],p,o))
    for p,o in [(RDF.type,OWL.DatatypeProperty),(RDFS.domain,OWL.Thing),(RDFS.range,XSD.string)]:g.add((E.identifier,p,o))
    restriction=BNode()
    for triple in [(E.Student,RDFS.subClassOf,restriction),(restriction,RDF.type,OWL.Restriction),(restriction,OWL.onProperty,E.belongsToGroup),(restriction,OWL.someValuesFrom,E.AcademicGroup)]:g.add(triple)
    for x in nodes.values():
        s=E[x["id"]]
        g.add((s,RDF.type,E[x["type"]]));g.add((s,RDFS.label,Literal(x["label"],lang="uk")));g.add((s,E.identifier,Literal(x["id"],datatype=XSD.string)))
    for a,r,b in edges:g.add((E[a],E[r],E[b]))
    sh=Graph()
    for cls,prop,target in [("Student","belongsToGroup","AcademicGroup"),("Teacher","belongsToDepartment","Department"),("Project","relatedTo","Course")]:
        shape=E[cls+"Shape"]; p=BNode()
        for triple in [(shape,RDF.type,SH.NodeShape),(shape,SH.targetClass,E[cls]),(shape,SH.property,p),(p,SH.path,E[prop]),(p,SH.minCount,Literal(1)),(p,SH.maxCount,Literal(1)),(p,SH["class"],E[target])]:sh.add(triple)
    ok,_,report=validate(g,shacl_graph=sh)
    if not ok: raise ValueError(report)
    sh.serialize(ONT/"shapes.ttl",format="turtle")
    g.serialize(ONT/"edugraph.ttl",format="turtle");g.serialize(ONT/"edugraph.owl",format="xml")
    before=len(g);DeductiveClosure(OWLRL_Semantics).expand(g);g.serialize(GOLD/"graph.ttl",format="turtle")
    net=nx.Graph();net.add_nodes_from(nodes);net.add_edges_from((a,b) for a,r,b in edges)
    analytics={"density":nx.density(net),"components":nx.number_connected_components(net),"clustering":nx.average_clustering(net)}
    for k,values in [("degree",nx.degree_centrality(net)),("pagerank",nx.pagerank(net)),("betweenness",nx.betweenness_centrality(net,k=min(64,len(net)),seed=SEED))]:
        analytics[k]=sorted(values.items(),key=lambda p:-p[1])[:20]
    result={"nodes":list(nodes.values()),"edges":edges,"quality":counts,"analytics":analytics,"asserted":before,"inferred":len(g)-before,"shacl":report,"properties":REL,"classes":len(TABLES)+1,"seconds":round(time.perf_counter()-start,3),"time":datetime.now(timezone.utc).isoformat()}
    dump(GOLD/"snapshot.json",result)
    with (ROOT/"reports/etl.jsonl").open("a",encoding="utf8") as log:log.write(json.dumps({k:result[k] for k in ("time","quality","asserted","inferred","seconds")})+"\n")
    return result
if __name__=="__main__":pipeline()

