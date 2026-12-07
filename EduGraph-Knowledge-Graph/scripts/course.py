from pathlib import Path
import json,re
from docx import Document
from docx.shared import Cm,Pt,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH as A
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
root=Path(__file__).resolve().parents[1]
docs=root/"docs"; d=Document();sec=d.sections[0]
sec.page_height=Cm(29.7);sec.page_width=Cm(21);sec.left_margin=Cm(3);sec.right_margin=Cm(1);sec.top_margin=sec.bottom_margin=Cm(2);sec.different_first_page_header_footer=True
normal=d.styles["Normal"];normal.font.name="Times New Roman";normal.font.size=Pt(14);pf=normal.paragraph_format;pf.first_line_indent=Cm(1.25);pf.alignment=A.JUSTIFY;pf.space_after=Pt(0);pf.line_spacing=1.5
for st in ("Heading 1","Heading 2","Caption"):
    s=d.styles[st];s.font.name="Times New Roman";s.font.size=Pt(14);s.font.bold=st!="Caption";s.font.italic=False;s.font.color.rgb=RGBColor(0,0,0);s.paragraph_format.first_line_indent=Cm(0);s.paragraph_format.space_before=Pt(4);s.paragraph_format.space_after=Pt(6);s.paragraph_format.alignment=A.CENTER if st!="Heading 2" else A.LEFT
def field(p,code):
    fld=OxmlElement("w:fldSimple");fld.set(qn("w:instr"),code);p._p.append(fld)
def line(text,align=A.CENTER,space=0,bold=False):
    p=d.add_paragraph();p.alignment=align;p.paragraph_format.first_line_indent=Cm(0);p.paragraph_format.space_before=Pt(space);p.add_run(text).bold=bold;return p
foot=sec.footer.paragraphs[0];foot.alignment=A.RIGHT;field(foot,"PAGE")
line("МІНІСТЕРСТВО ОСВІТИ І НАУКИ УКРАЇНИ")
line("НАЦІОНАЛЬНИЙ УНІВЕРСИТЕТ «ПОЛТАВСЬКА ПОЛІТЕХНІКА ІМЕНІ ЮРІЯ КОНДРАТЮКА»")
line("Навчально-науковий інститут інформаційних технологій і робототехніки")
line("Кафедра комп’ютерних та інформаційних технологій і систем")
line("КУРСОВА РОБОТА",space=45,bold=True)
line("з навчальної дисципліни\n«Методи та засоби інженерії даних та знань»")
line("на тему",space=5)
line("«EduGraph — інформаційно-аналітична система побудови та аналізу графа знань освітнього середовища»",bold=True)
p=line("Виконала:\nстудентка групи 501-ТН\nЧернушенко Валерія Юріївна\nПеревірила:\nстарший викладач\nГайтан Олена Миколаївна",A.LEFT,35);p.paragraph_format.left_indent=Cm(8)
line("Полтава 2026",space=35)
d.add_page_break();line("ЗМІСТ",bold=True);field(d.add_paragraph(),'TOC \\o "1-2" \\h \\z \\u')
names={"1":"РОЗДІЛ 1. ПІДХОДИ ДО ПОБУДОВИ ОНТОЛОГІЙ У СФЕРІ ОХОРОНИ ЗДОРОВ’Я, ОСВІТИ ТА ФІНАНСІВ","2":"РОЗДІЛ 2. ПРОЄКТУВАННЯ АРХІТЕКТУРИ ДАНИХ ТА ML-ПАЙПЛАЙНА","3":"РОЗДІЛ 3. РЕАЛІЗАЦІЯ ETL/ELT ТА СИСТЕМИ МАШИННОГО НАВЧАННЯ"}
figs={"2.3":("2.1","diagrams/physical","Фізична модель зберігання даних"),"2.4":("2.2","diagrams/architecture","Загальна архітектура системи EduGraph"),"2.5":("2.3","diagrams/logical","Логічна модель освітнього графа"),"2.6":("2.4","diagrams/etl","Послідовність етапів ETL"),"2.7":("2.5","diagrams/features","Формування ознак пари"),"3.1":("3.1","screenshots/01-overview","Огляд графа знань"),"3.2":("3.2","screenshots/10-etl","Результати очищення даних"),"3.3":("3.3","screenshots/06-ontology","Ієрархія та результати перевірки"),"3.4":("3.4","screenshots/11-query","Виконання запиту SPARQL"),"3.5":("3.5","screenshots/12-pca","Проєкція векторів вузлів"),"3.7":("3.6","screenshots/15-confusion","Матриці помилок моделей"),"3.8":("3.7","screenshots/16-inference","Прогноз для вибраної пари"),"3.9":("3.8","screenshots/22-model-registry","Реєстр моделей MLflow")}
def table(title,rows):
    line(title,A.LEFT,6);t=d.add_table(rows=0,cols=len(rows[0]));t.style="Table Grid"
    for i,row in enumerate(rows):
        for cell,v in zip(t.add_row().cells,row):
            p=cell.paragraphs[0];p.paragraph_format.first_line_indent=Cm(0);p.paragraph_format.line_spacing=1.05;p.alignment=A.LEFT;r=p.add_run(str(v));r.font.size=Pt(12);r.bold=i==0
sections=[]
for s in (docs/"sections.txt").read_text(encoding="utf8").splitlines():
    if re.match(r"^\d\.\d+\. ",s) or s in ("ВСТУП","ВИСНОВКИ"):sections.append((s,[]))
    else:sections[-1][1].append(s)
for title,paras in sections:
    d.add_page_break();key=".".join(title.split(".")[:2])
    if re.match(r"^[123]\.1\. ",title):d.add_heading(names[title[0]],1)
    d.add_heading(title,2 if title[0].isdigit() else 1)
    for p in paras:d.add_paragraph(p)
    if key in figs:
        num,img,caption=figs[key];p=line("");p.add_run().add_picture(str(root/(img+".png")),width=Cm(15.1));d.add_paragraph(f"Рисунок {num} – {caption}",style="Caption")
    if key=="1.6":table("Таблиця 1.1 – Порівняння моделей знань",[["Галузь","Артефакт","Контекст ідентифікації"],["Медицина","SNOMED CT / FHIR","Клінічне поняття та ресурс обміну"],["Біологія","Gene Ontology","Термін, анотація та її підстава"],["Освіта","LRMI / Schema.org","Ресурс, дисципліна й окреме проведення"],["Ринок праці","ESCO","Навичка та її зв’язок із професією"],["Фінанси","FIBO","Сторона, роль і договір"]])
    if key=="2.1":
        from collections import Counter
        counts=Counter(n["type"] for n in json.loads((root/"data/gold/snapshot.json").read_text(encoding="utf8"))["nodes"])
        pairs=list(counts.items());table("Таблиця 2.1 – Екземпляри предметних класів",[["Клас","Кількість","Клас","Кількість"]]+[[*a,*b] for a,b in zip(pairs[:6],pairs[6:])])
    if key=="3.6":table("Таблиця 3.1 – Тестові метрики для 300 прихованих пар",[["Модель","Accuracy","Macro F1","Weighted F1"],["Random Forest","0,677","0,657","0,674"],["Logistic Regression","0,513","0,493","0,473"],["Частіший клас","0,600","0,375","0,450"]])
d.add_page_break();d.add_heading("СПИСОК ВИКОРИСТАНИХ ДЖЕРЕЛ",1)
sources=[
("Hogan A. et al. Knowledge Graphs. ACM Computing Surveys, 54(4), 2021","https://arxiv.org/abs/2003.02320"),
("W3C. RDF 1.1 Concepts and Abstract Syntax. 2014","https://www.w3.org/TR/rdf11-concepts/"),
("SNOMED International. What is SNOMED CT?","https://www.snomed.org/what-is-snomed-ct"),
("Gene Ontology Consortium. Gene Ontology overview","https://geneontology.org/docs/ontology-documentation/"),
("HL7 International. FHIR R5. Resource Description Framework (RDF) Representation. 2023","https://hl7.org/fhir/R5/rdf.html"),
("Schema.org. Course","https://schema.org/Course"),
("DCMI. Learning Resource Metadata Initiative","https://www.dublincore.org/specifications/lrmi/"),
("European Commission. What is ESCO?","https://esco.ec.europa.eu/en/about-esco/what-esco"),
("EDM Council. Financial Industry Business Ontology","https://spec.edmcouncil.org/fibo/"),
("W3C. OWL 2 Web Ontology Language Profiles. Second edition. 2012","https://www.w3.org/TR/owl2-profiles/"),
("W3C. Shapes Constraint Language (SHACL). 2017","https://www.w3.org/TR/shacl/"),
("W3C. SPARQL 1.1 Query Language. 2013","https://www.w3.org/TR/sparql11-query/"),
("Grover A., Leskovec J. node2vec: Scalable Feature Learning for Networks. KDD, 2016","https://snap.stanford.edu/node2vec/"),
("MLflow. ML Model Registry. Документація","https://mlflow.org/docs/latest/ml/model-registry/"),
("Scikit-learn. Metrics and scoring: quantifying the quality of predictions","https://scikit-learn.org/stable/modules/model_evaluation.html")]
for i,(t,url) in enumerate(sources,1):d.add_paragraph(f"{i}. {t}. {url}")
d.add_heading("ДОДАТОК А. Матеріали відтворення",1).paragraph_format.page_break_before=True
for p in ["Вихідний код розміщено у backend/, frontend/ та ml/. Для локального відтворення виконайте setup.bat, далі start.bat. Для повторного навчання виконайте train.bat та перезапустіть сервіси.","Результати експерименту збережені у data/gold/metrics.json. Списки пар для кожної вибірки містяться у data/gold/split.json. Обидві серіалізації онтології, форми та колекції запитів розташовані в ontology/.","У screenshots/index.md кожне зображення має назву та посилання. У reports/testing_report.md наведено результати перевірок. Додаткові схеми векторизації, інференсу й реєстру доступні у diagrams/ у двох форматах."]:d.add_paragraph(p)
d.core_properties.author="Чернушенко Валерія Юріївна";d.save(docs/"Курсова_Чернушенко_ВЮ_501-ТН_EduGraph.docx")


