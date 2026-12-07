from pathlib import Path
from playwright.sync_api import sync_playwright,expect
root=Path(__file__).resolve().parents[1]
out=root/"screenshots"; index=[];errors=[]
with sync_playwright() as w:
    browser=w.chromium.launch(channel="msedge",headless=True)
    pg=browser.new_page(viewport={"width":1920,"height":1080},device_scale_factor=1)
    pg.on("pageerror",lambda e:errors.append(str(e)))
    pg.on("console",lambda msg:errors.append(msg.text) if msg.type=="error" else None)
    def shot(name,caption):
        pg.wait_for_timeout(350)
        pg.screenshot(path=out/(name+".png"))
        index.append(f"- [{caption}]({name}.png)")
        (out/"index.md").write_text("# Скриншоти EduGraph\n\n"+"\n".join(index),encoding="utf8")
    def nav(name):pg.locator("aside").get_by_role("button",name=name,exact=True).click()
    pg.goto("http://127.0.0.1:5173");pg.get_by_text("Огляд освітнього графа").wait_for();shot("01-overview","Огляд освітнього графа")
    nav("Граф знань");shot("02-graph","Інтерактивний граф")
    pos=pg.locator(".graph").evaluate("el => el._cyreg.cy.nodes()[1].renderedPosition()");pg.locator(".graph").click(position=pos);shot("03-node","Панель властивостей вузла")
    pg.locator(".controls select").nth(1).select_option("enrolledIn");shot("04-filter","Фільтр за enrolledIn")
    pg.locator(".controls select").nth(1).select_option("");pg.get_by_role("button",name="Найкоротший шлях").click();shot("05-path","Шлях між вибраними вузлами")
    for name in ["Експорт JSON","Експорт PNG"]:
        with pg.expect_download() as dl:pg.get_by_role("button",name=name).click()
        assert Path(dl.value.path()).stat().st_size>10
    nav("Онтологія");shot("06-ontology","Класи та результати SHACL");pg.get_by_text("Об’єктні властивості",exact=True).scroll_into_view_if_needed();shot("07-properties","Domain та range властивостей")
    pg.get_by_role("button",name="Переглянути Turtle").click();pg.locator("pre").last.scroll_into_view_if_needed();shot("08-turtle","Серіалізація Turtle")
    nav("Інтеграція даних")
    for name in ["students.csv","skills.json"]:
        pg.locator('input[type=file]').set_input_files(root/"data/bronze"/name)
        pg.get_by_role("button",name="Перегляд",exact=True).click()
        pg.locator("table").wait_for();shot("09-"+name.split(".")[0],"Попередній перегляд "+name)
    pg.get_by_role("button",name="Повторити ETL").click();pg.get_by_text("ETL завершено").wait_for(timeout=60000);shot("10-etl","Результат повторного ETL")
    nav("Запити онтології");pg.get_by_role("button",name="Виконати SELECT").click();pg.locator("table").wait_for();shot("11-query","Таблична відповідь SPARQL")
    with pg.expect_download():pg.get_by_role("button",name="Експорт CSV").click()
    nav("Graph Embeddings");pg.locator("table tr").nth(2).wait_for();shot("12-pca","Проєкція PCA");pg.get_by_role("button",name="Знайти подібні").click();pg.locator("table").scroll_into_view_if_needed();shot("13-similarity","Найближчі вектори")
    nav("Класифікація");shot("14-models","Порівняння моделей");pg.get_by_text("Logistic Regression · матриця помилок").scroll_into_view_if_needed();shot("15-confusion","Матриці помилок")
    nav("Прогнозування");pg.get_by_role("button",name="Отримати прогноз").click();pg.locator("table").wait_for();shot("16-inference","Імовірності типів зв’язку")
    nav("Аналітика");shot("17-analytics","Центральності графа")
    nav("MLflow");shot("18-registry","Версія та ідентифікатор запуску")
    nav("Про проєкт");shot("19-about","Відомості про проєкт")
    pg.get_by_role("button",name="Змінити тему").click();nav("Огляд");shot("20-light","Світла тема огляду")
    pg.get_by_placeholder("Пошук за назвою або кодом сутності").fill("STUDENT-001");pg.locator(".results button").first.click();assert pg.get_by_label("Центр").input_value()=="STUDENT-001"
    pg.goto("http://127.0.0.1:5000");pg.wait_for_timeout(1800);shot("21-mlflow","MLflow Tracking")
    pg.goto("http://127.0.0.1:5000/#/models/EduGraph-Relation");pg.get_by_text("EduGraph-Relation",exact=False).first.wait_for(timeout=15000);shot("22-model-registry","MLflow Model Registry")
    pg.goto("http://127.0.0.1:8000/docs",wait_until="domcontentloaded");pg.locator(".swagger-ui").first.wait_for(timeout=20000);shot("23-swagger","Документація Swagger")
    browser.close()
(root/"reports/browser.txt").write_text("\n".join(errors) or "No browser errors observed.",encoding="utf8")



