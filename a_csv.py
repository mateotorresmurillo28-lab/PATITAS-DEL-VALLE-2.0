import csv
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

source=Path(sys.argv[1] if len(sys.argv)>1 else "resultados.xml")
target=Path("informe_pruebas.csv")
root=ET.parse(source).getroot()
rows=[]
for case in root.iter("testcase"):
    failed=case.find("failure") is not None or case.find("error") is not None
    skipped=case.find("skipped") is not None
    rows.append({"prueba":case.get("name",""),"clase":case.get("classname",""),"duracion_segundos":case.get("time",""),"resultado":"FALLÓ" if failed else "OMITIDA" if skipped else "PASÓ"})
with target.open("w",newline="",encoding="utf-8-sig") as f:
    writer=csv.DictWriter(f,fieldnames=("prueba","clase","duracion_segundos","resultado")); writer.writeheader(); writer.writerows(rows)
print(f"Se escribió {target} con {len(rows)} resultados leídos de {source}.")
