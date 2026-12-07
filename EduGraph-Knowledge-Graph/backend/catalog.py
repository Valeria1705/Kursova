"""Schema shared by generation, RDF mapping and query templates."""
from pathlib import Path
import json
ROOT = Path(__file__).resolve().parents[1]
BRONZE, SILVER, GOLD = [ROOT / "data" / s for s in ("bronze","silver","gold")]
ONT = ROOT / "ontology"
BASE = "https://edugraph.example/edu/"
SEED = 41
# file stem, class, count, display name
TABLES = [
 ("university","University",1,"Університет"),("departments","Department",5,"Кафедра"),
 ("programs","EducationalProgram",5,"Освітня програма"),("groups","AcademicGroup",8,"Група"),
 ("teachers","Teacher",25,"Викладач"),("students","Student",200,"Студент"),
 ("courses","Course",40,"Дисципліна"),("competencies","Competency",40,"Компетентність"),
 ("skills","Skill",60,"Навичка"),("learning_resources","LearningResource",80,"Ресурс"),
 ("projects","Project",100,"Проєкт"),("assessments","Assessment",40,"Оцінювання")]
REL = {
 "studiesAt":("Student","University","навчається в"), "belongsToGroup":("Student","AcademicGroup","належить до групи"),
 "teaches":("Teacher","Course","викладає"), "enrolledIn":("Student","Course","вивчає"),
 "interestedIn":("Student","Course","цікавиться"), "hasCompetency":("Course","Competency","формує компетентність"),
 "developsSkill":("Course","Skill","розвиває навичку"),"requiresSkill":("Course","Skill","потребує навички"),
 "hasPrerequisite":("Course","Course","має передумову"),"belongsToDepartment":("Teacher","Department","працює на кафедрі"),
 "completesProject":("Student","Project","виконує проєкт"),"usesResource":("Course","LearningResource","використовує ресурс"),
 "includesCourse":("EducationalProgram","Course","містить дисципліну"),"relatedTo":("Project","Course","стосується дисципліни"),
 "followsProgram":("AcademicGroup","EducationalProgram","навчається за програмою"),"assesses":("Assessment","Course","оцінює результати")}
TOPICS = ["Аналітика даних","Комп’ютерні мережі","Інженерія ПЗ","Кібербезпека","Робототехніка"]
def dump(path, value):
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding="utf8")
def read(path):
    return json.loads(path.read_text(encoding="utf8"))
def uid(cls,i):
    return f"{cls.upper()}-{i+1:03}"

