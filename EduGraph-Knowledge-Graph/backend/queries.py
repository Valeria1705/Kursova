from rdflib.plugins.sparql.parser import parseQuery
from rdflib.plugins.sparql.parserutils import CompValue
from pyparsing import ParseResults
from rdflib import URIRef
from .catalog import *

PREFIX="PREFIX edu: <"+BASE+">\n"
SAMPLES={
"Студенти освітньої програми":"SELECT ?student WHERE { ?student edu:belongsToGroup/edu:followsProgram edu:EDUCATIONALPROGRAM-001 } LIMIT 50",
"Компетентності дисципліни":"SELECT ?course WHERE { ?course edu:hasCompetency edu:COMPETENCY-001 }",
"Викладачі кафедри":"SELECT ?teacher WHERE { ?teacher edu:belongsToDepartment edu:DEPARTMENT-001 }",
"Необхідні навички":"SELECT ?course ?skill WHERE { ?course edu:requiresSkill ?skill } LIMIT 30",
"Передумови":"SELECT ?course ?prior WHERE { ?course edu:hasPrerequisite+ ?prior } LIMIT 40",
"Ресурси для студента":"SELECT DISTINCT ?resource WHERE { edu:STUDENT-001 edu:enrolledIn/edu:usesResource ?resource }",
"Спільні компетентності":"SELECT DISTINCT ?other WHERE { edu:STUDENT-001 edu:enrolledIn/edu:hasCompetency ?c . ?other edu:enrolledIn/edu:hasCompetency ?c FILTER (?other != edu:STUDENT-001) } LIMIT 25",
"Популярність дисциплін":"SELECT ?course (COUNT(?s) AS ?count) WHERE { ?s edu:enrolledIn ?course } GROUP BY ?course ORDER BY DESC(?count) LIMIT 10",
"Роботи студентів":"SELECT ?student ?project WHERE { ?student edu:completesProject ?project } LIMIT 25",
"Дисципліни програми":"SELECT ?program ?course WHERE { ?program edu:includesCourse ?course } LIMIT 25",
"Особи після виведення":"SELECT (COUNT(?p) AS ?count) WHERE { ?p a edu:Person }",
"Зацікавлення студента":"SELECT ?course WHERE { edu:STUDENT-001 edu:interestedIn ?course }"}
def checked(text):
    if len(text)>5000: raise ValueError("Запит перевищує 5000 символів")
    tree=parseQuery(text)
    def inspect(x):
        if isinstance(x,CompValue):
            if x.name in {"ServiceGraphPattern","DatasetClause","Function","Builtin_IRI","Builtin_URI"}:raise ValueError("Дозволено локальні запити SELECT")
            for v in x.values():inspect(v)
        elif isinstance(x,(list,tuple,ParseResults)):
            for v in x:inspect(v)
    if tree[1].name!="SelectQuery":raise ValueError("Дозволено лише SELECT")
    inspect(tree);return text
def export():
    (ONT/"queries.sparql").write_text("\n\n".join("# "+k+"\n"+PREFIX+v for k,v in SAMPLES.items()),encoding="utf8")
    (ONT/"queries.cypher").write_text("\n\n".join(f"// {label}\nMATCH (a:{a})-[:{r}]->(b:{b}) RETURN a,b LIMIT 30;" for r,(a,b,label) in REL.items()),encoding="utf8")
if __name__=="__main__":export()

