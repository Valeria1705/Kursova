"""Generate all diagrams from explicit nodes, layers and directed edges."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch,FancyArrowPatch
root=Path(__file__).resolve().parents[1]
figures={
"architecture":("Загальна архітектура EduGraph",[["CSV / JSON"],["ETL і форми SHACL"],["RDF / OWL","Граф навчання"],["SPARQL","Node2Vec та моделі"],["FastAPI","MLflow"],["Вебінтерфейс"]],[(0,1),(1,2),(1,3),(2,4),(3,5),(4,6),(5,6),(5,7),(6,8),(7,8)]),
"logical":("Логічна модель освітнього графа",[["Студент","Викладач"],["Група","Дисципліна","Кафедра"],["Програма","Компетентність","Навичка","Ресурс"]],[(0,2,"належить"),(0,3,"вивчає"),(1,3,"викладає"),(1,4,"працює"),(2,5,"програма"),(3,6,"формує"),(3,7,"розвиває"),(3,8,"використовує")]),
"hierarchy":("Класи, підкласи та екземпляри",[["owl:Thing"],["Person","Course"],["Student","Teacher","COURSE-001"],["STUDENT-001","TEACHER-001"]],[(0,1),(0,2),(1,3),(1,4),(2,5),(3,6),(4,7)]),
"physical":("Фізична модель зберігання",[["bronze/\nCSV та JSON"],["silver/\nтаблиці CSV"],["ontology/\nTurtle та RDF/XML","gold/\nзнімок і граф"],["gold/\nвектори та поділ","reports/\nжурнал ETL"],["models/\nпакет інференсу","mlruns/ + SQLite\nверсії й метрики"]],[(0,1),(1,2),(1,3),(3,4),(3,5),(4,6),(4,7)]),
"etl":("Послідовність інтеграції даних",[["Читання\nCSV / JSON"],["Профілювання\nта нормалізація"],["Дедуплікація\nза ключами"],["Перевірка\nсигнатур ребер"],["RDF-мапінг\nі SHACL"],["Виведення\nта знімок"]],[(i,i+1) for i in range(5)]),
"layers":("Bronze, Silver і Gold",[["Bronze\n13 джерел"],["Silver\n604 сутності","Silver\n3168 зв’язків"],["Gold\nграф та аналітика","Gold\nвектори й ознаки"],["Запити\nта візуалізація","Моделі\nта прогноз"]],[(0,1),(0,2),(1,3),(2,3),(1,4),(2,4),(3,5),(4,6)]),
"features":("Побудова ознак для пари Student–Course",[["Студент x ∈ ℝ³²","Курс y ∈ ℝ³²"],["Пара (x, y)"],["Добуток · 32","Різниця · 32","Конкатенація · 64","Косинус · 1"],["Вектор\nіз 129 ознак"]],[(0,2),(1,2),(2,3),(2,4),(2,5),(2,6),(3,7),(4,7),(5,7),(6,7)]),
"embedding":("Навчання векторних подань",[["Явні ребра"],["Вилучення\n600 пар"],["12 обходів\nдо 20 вузлів"],["Skip-gram\n5 епох"],["32 координати\nна вузол"],["PCA","Подібність","Ознаки пар"]],[(0,1),(1,2),(2,3),(3,4),(4,5),(4,6),(4,7)]),
"training":("Вибір моделі та незалежне оцінювання",[["2000 пар"],["Навчання\n1400 пар","Валідація\n300 пар","Тест\n300 пар"],["Ліс та регресія","Критерій macro F1"],["Вибрана модель"],["Тестовий звіт"]],[(0,1),(0,2),(0,3),(1,4),(2,5),(4,6),(5,6),(6,7),(3,7)]),
"inference":("Шлях запиту до оцінок моделі",[["Коди студента\nі дисципліни"],["Перевірка типів\nта словника"],["Два вектори\nпо 32 числа"],["129 ознак"],["Тип зв’язку","Існування ребра"],["Ймовірності\nу вебінтерфейсі"]],[(0,1),(1,2),(2,3),(3,4),(3,5),(4,6),(5,6)]),
"tracking":("Від запуску експерименту до Model Registry",[["Навчальний запуск"],["Параметри","Метрики","Вектори та модель"],["SQLite\nметадані","mlruns/\nартефакти"],["Версія\nEduGraph-Relation"]],[(0,1),(0,2),(0,3),(1,4),(2,4),(3,5),(4,6),(5,6)])}
for slug,(title,layers,edges) in figures.items():
    count=len(layers);height=max(2.45,max(map(len,layers))*.84+1)
    fig,ax=plt.subplots(figsize=(12,height));ax.set(xlim=(-.55,count-.45),ylim=(-.05,1.05));ax.axis("off")
    coords=[];w=.81;h=min(.24,.57/max(map(len,layers)))
    for j,layer in enumerate(layers):
        for k,label in enumerate(layer):
            y=.5 if len(layer)==1 else .91-.82*k/(len(layer)-1)
            coords.append((j,y))
            ax.add_patch(FancyBboxPatch((j-w/2,y-h/2),w,h,boxstyle="round,pad=.012,rounding_size=.025",linewidth=1.3,edgecolor="#8589c8",facecolor="#eff0fc",zorder=3))
            ax.text(j,y,label,ha="center",va="center",fontsize=10 if count>4 else 12,color="#171e3c",zorder=4)
    for a,b,*label in edges:
        x,y=coords[a];u,v=coords[b]
        arrow=FancyArrowPatch((x+w/2,y),(u-w/2,v),arrowstyle="-|>",mutation_scale=13,color="#546790",lw=1.4,connectionstyle="arc3,rad=0" if u-x<=1 else "arc3,rad=.17")
        ax.add_patch(arrow)
        if label:ax.text((x+u)/2,(y+v)/2+.027,label[0],ha="center",fontsize=8,color="#465579",bbox={"fc":"white","ec":"none","pad":0})
    ax.set_title(title,loc="left",fontweight="bold",fontsize=18,pad=12)
    fig.tight_layout()
    for ext in ("png","svg"):fig.savefig(root/f"diagrams/{slug}.{ext}",dpi=150,bbox_inches="tight")
    plt.close(fig)

