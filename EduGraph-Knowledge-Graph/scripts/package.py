"""Produce a portable project archive and verify every ZIP member's CRC."""
from pathlib import Path
import os,sqlite3,tempfile,zipfile
from contextlib import closing
from registry_paths import relocate
root=Path(__file__).resolve().parents[1]
archive=root.parent/"EduGraph_FINAL.zip"
exclude={".venv","node_modules",".git","__pycache__",".pytest_cache","dist",".env"}
with tempfile.TemporaryDirectory() as tmp:
    backup=Path(tmp)/"mlflow.db"
    with closing(sqlite3.connect(root/"mlflow.db")) as src,closing(sqlite3.connect(backup)) as dst:src.backup(dst)
    relocate(backup,None)
    target=Path(tmp)/archive.name
    with zipfile.ZipFile(target,"w",zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for base,dirs,files in os.walk(root):
            dirs[:]=[n for n in dirs if n not in exclude and ".local." not in n]
            for n in files:
                if n in exclude or n.startswith(("mlflow.db","~$")) or ".local." in n or n.endswith((".pyc",".zip")):continue
                p=Path(base)/n
                z.write(p,root.name+"/"+p.relative_to(root).as_posix())
        z.write(backup,root.name+"/mlflow.db")
    with zipfile.ZipFile(target) as z:
        assert z.testzip() is None
        names=z.namelist()
        assert all(any(name.endswith(suffix) for name in names) for suffix in [".pptx",".docx",".pdf","/metrics.json","/mlflow.db","/inference.joblib","/package-lock.json"])
        print(len(names),"files; CRC OK")
    import shutil
    shutil.copyfile(target,archive.with_suffix(".zip.tmp"));os.replace(archive.with_suffix(".zip.tmp"),archive)


