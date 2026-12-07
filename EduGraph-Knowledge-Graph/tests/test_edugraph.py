import pytest
from rdflib import Graph
from rdflib.compare import isomorphic
from backend.catalog import *
from backend.queries import checked,PREFIX,SAMPLES
from backend.app import predict,similar,query,Query
from pyshacl import validate
@pytest.mark.parametrize("name",list(SAMPLES))
def test_template(name):
    assert query(Query(text=PREFIX+SAMPLES[name]))["rows"]
@pytest.mark.parametrize("q",["SELECT * FROM <file:///invalid> WHERE {?s ?p ?o}","SELECT * WHERE { SERVICE <https://example.invalid> {?s ?p ?o} }","DELETE WHERE {?s ?p ?o}"])
def test_local_select_only(q):
    with pytest.raises(Exception):checked(q)
def test_serializations():
    a=Graph().parse(ONT/"edugraph.ttl")
    assert isomorphic(a,Graph().parse(ONT/"edugraph.owl",format="xml"))
    assert validate(a,shacl_graph=Graph().parse(ONT/"shapes.ttl"))[0]
def test_split():
    parts=read(GOLD/"split.json");groups=[{frozenset((a,b)) for a,r,b in edges} for edges in parts.values()]
    assert len(set.union(*groups))==sum(map(len,groups))
def test_inference():
    out=predict("STUDENT-001","COURSE-001")
    assert abs(sum(out["probabilities"].values())-1)<1e-6 and 0<=out["existence"]<=1
    assert len(similar("STUDENT-001"))==10

