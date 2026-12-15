import csv
import os
import subprocess
from pathlib import Path

root=Path(__file__).resolve().parent
checks=[]
def record(name,ok,detail): checks.append({"comprobacion":name,"resultado":"OK" if ok else "REVISAR","detalle":detail})
record("requirements.txt",(root/"requirements.txt").exists(),"Dependencias declaradas")
record("build.sh",(root/"build.sh").exists(),"Script de construcción disponible")
record(".python-version",(root/".python-version").exists(),"Versión de Python fijada")
record(".gitignore",(root/".gitignore").exists(),"Exclusiones de secretos y entorno local")
record("SECRET_KEY",bool(os.environ.get("SECRET_KEY")),"Variable presente en entorno actual; no se muestra su valor")
record("DATABASE_URL",bool(os.environ.get("DATABASE_URL")),"Variable presente en entorno actual; no se muestra su valor")
try:
    p=subprocess.run([os.environ.get("PYTHON","python"),"manage.py","check","--deploy"],cwd=root,text=True,capture_output=True,timeout=90)
    record("Django check --deploy",p.returncode==0,(p.stdout+p.stderr).strip()[-1500:])
except Exception as exc: record("Django check --deploy",False,str(exc))
with (root/"revision_despliegue.csv").open("w",newline="",encoding="utf-8-sig") as f:
    w=csv.DictWriter(f,fieldnames=("comprobacion","resultado","detalle"));w.writeheader();w.writerows(checks)
print(f"Revision guardada en revision_despliegue.csv: {sum(c['resultado']=='OK' for c in checks)}/{len(checks)} comprobaciones OK")
