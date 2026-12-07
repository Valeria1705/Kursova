"""Run the classifier and read MLflow artifacts from an extracted copy."""
from pathlib import Path
import tempfile,subprocess,sys,zipfile
root=Path(__file__).resolve().parents[1]
code="""
import json,sys
from pathlib import Path
from scripts.registry_paths import relocate
relocate('mlflow.db',Path.cwd())
from backend.app import predict,query,Query
from backend.queries import PREFIX,SAMPLES
from mlflow import MlflowClient
client=MlflowClient(tracking_uri='sqlite:///mlflow.db')
m=client.get_model_version('EduGraph-Relation','1')
assert client.list_artifacts(m.run_id)
info=json.loads(Path('data/gold/metrics.json').read_text())
assert m.run_id==info['run_id']
assert Path(client.download_artifacts(m.run_id,'classification_report.json')).is_file()
assert abs(sum(predict('STUDENT-001','COURSE-001')['probabilities'].values())-1)<1e-6
assert all(query(Query(text=PREFIX+q))['rows'] for q in SAMPLES.values())
print('Archive: 12 queries, inference, registry v1 and run artifact OK')
"""
with tempfile.TemporaryDirectory() as temp:
    with zipfile.ZipFile(root.parent/"EduGraph_FINAL.zip") as z:
        assert z.testzip() is None
        z.extractall(temp)
    subprocess.run([sys.executable,"-c",code],cwd=Path(temp)/root.name,check=True)

