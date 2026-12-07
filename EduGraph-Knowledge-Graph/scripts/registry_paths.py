"""Relocate only this project's MLflow artifact URIs in an SQLite copy."""
from pathlib import Path
import sqlite3
def relocate(db,root):
    if not Path(db).exists():return
    prefix="file:"+Path(root).resolve().as_posix()+"/" if root else ""
    with sqlite3.connect(db,timeout=30) as conn:
        for table,col in [("experiments","artifact_location"),("runs","artifact_uri"),("logged_models","artifact_location"),("model_versions","storage_location")]:
            for rowid,uri in conn.execute(f"SELECT rowid,{col} FROM {table} WHERE {col} IS NOT NULL").fetchall():
                normalized=uri.replace("\\","/")
                if normalized.startswith("mlruns/"):suffix=normalized
                elif "/mlruns/" in normalized:suffix="mlruns/"+normalized.rsplit("/mlruns/",1)[1]
                else:continue
                new=prefix+suffix
                if new!=uri:conn.execute(f"UPDATE {table} SET {col}=? WHERE rowid=?",(new,rowid))

