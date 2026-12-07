import fs from "node:fs/promises";
import {pathToFileURL} from "node:url";
const {Presentation,PresentationFile}=await import(process.env.ARTIFACT_MODULE?pathToFileURL(process.env.ARTIFACT_MODULE).href:"@oai/artifact-tool");
const deck=Presentation.create({slideSize:{width:1280,height:720}});
const slides=[
["EduGraph","Граф знань освітнього середовища","Чернушенко Валерія Юріївна · 501-ТН\nПолтавська політехніка · 2026",""],
["Від навчального плану до потрібного ресурсу","Коди дисциплін з’єднують записи з різних джерел.","Одне питання потребує кількох переходів: студент → дисципліна → ресурс. Помилка ключа розриває цей шлях.","screenshots/05-path"],
["Мета та завдання","Зібрати освітні дані у граф і перевірити, що його структура розповідає про приховані зв’язки.","Інтегрувати джерела. Перевірити онтологію. Порівняти два класифікатори на однакових парах Student–Course.","diagrams/layers"],
["Що визначає онтологія","Кожне відношення має власне значення, напрям і припустимі типи сутностей.","Клінічне поняття у SNOMED CT, навчальний ресурс у LRMI та роль сторони у FIBO потребують різного контексту.","diagrams/logical"],
["Архітектура EduGraph","Bronze зберігає джерела, Silver — узгоджені ключі, Gold — граф та аналітичні результати.","FastAPI обслуговує React. RDFLib виконує SPARQL, NetworkX обчислює центральності. Навчальний граф формується окремо.","diagrams/architecture"],
["13 класів та 16 типів зв’язків","SHACL перевіряє фактичні значення. OWL-RL виводить нові твердження.","200 студентів і 25 викладачів належать до класу Person. Після замикання відповідь запиту містить 225 осіб.","screenshots/06-ontology"],
["ETL зберіг 3772 записи","3798 сирих рядків → 604 сутності та 3168 відношень.","Вилучено 13 дублікатів, 12 записів із пропусками та одне хибне посилання. Ще 12 записів збережено після нормалізації.","screenshots/10-etl"],
["Як перевірити відповідь графа","Дванадцять шаблонів SPARQL повернули дані під час тестування.","Шлях belongsToGroup / followsProgram знаходить студентів програми. Табличну відповідь можна експортувати у CSV.","screenshots/11-query"],
["Вектори навчено без прихованих пар","Для 604 вузлів отримано по 32 координати. На екрані показано перші дві компоненти PCA.","До випадкових блукань вилучено 600 пар. Для класифікації використано повні вектори та 129 ознак пари.","screenshots/12-pca"],
["Random Forest отримав macro F1 0,657","Результат обчислено на 300 тестових парах. Базове правило отримало 0,375, логістична регресія — 0,493.","Випадковий ліс правильно розпізнав 137 із 180 зарахувань і 66 зі 120 проявів інтересу.","screenshots/14-models"],
["Від експерименту до версії моделі","У MLflow зареєстровано EduGraph-Relation v1. Усі 18 автоматизованих тестів пройдено.","Параметри, метрики, матриці помилок та вектори доступні за запуском. Локальний API повертає прогноз для вибраної пари.","screenshots/22-model-registry"],
["Межі застосування","Структура синтетичного графа допомогла розрізнити два типи зв’язку.","Окрема задача існування ребра дала macro F1 0,413. Для практичного впровадження потрібні незалежні дані та перевірка нових вузлів.","screenshots/16-inference"]];
function box(slide,name,value,x,y,w,h,size,color,bold=false){let a=slide.shapes.add({name,geometry:"textbox",position:{left:x,top:y,width:w,height:h},fill:"none",line:{style:"solid",fill:"none",width:0}});a.text=value;a.text.style={fontFamily:"Arial",typeface:"Arial",fontSize:size+"pt",color,bold,verticalAlignment:"middle"}}
for(const [i,[title,lead,detail,img]] of slides.entries()){
 let s=deck.slides.add();s.background.fill=i?"#F5F6FA":"#111827";
 if(!i){box(s,"Назва",title,70,150,1030,120,66,"#F1F5F9",true);box(s,"Тема",lead,74,285,1140,82,35,"#ABAFFF");box(s,"Автор",detail,76,490,1120,100,21,"#F1F5F9");continue}
 box(s,"Заголовок",title,48,30,1190,85,32,"#172033",true);box(s,"Теза",lead,48,125,1175,96,22,"#36415C");
 const b=await fs.readFile(img+".png");s.images.add({blob:b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),contentType:"image/png",alt:title,fit:"contain",position:{left:48,top:245,width:770,height:420}});
 box(s,"Пояснення",detail,852,270,370,330,21,"#3D4970");box(s,"Номер",String(i+1),1170,656,60,35,13,"#65708B");
}
await (await PresentationFile.exportPptx(deck)).save("docs/EduGraph_Захист.pptx");

