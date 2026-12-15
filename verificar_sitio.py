import csv
import sys
import urllib.error
import urllib.request

base=(sys.argv[1] if len(sys.argv)>1 else "http://127.0.0.1:8000").rstrip("/")
checks=[("inicio","/","HTML principal"),("tienda","/catalogo/","Catálogo"),("servicios","/catalogo/servicios/","Servicios"),("login","/usuarios/login/","Autenticación"),("admin","/admin/login/","Administración Django"),("css","/static/css/site.css","Hoja de estilos"),("css-editorial","/static/css/editorial.css","Estilos del rediseño"),("javascript","/static/js/site.js","Animaciones e interacciones"),("foto-portada","/static/images/perro-portada.jpg","Fotografía principal"),("foto-gato","/static/images/gato-curioso.jpg","Fotografía de gato"),("foto-peluqueria","/static/images/peluqueria-canina.jpg","Fotografía de peluquería"),("foto-paseo","/static/images/paseo-canino.jpg","Fotografía de paseo"),("foto-pradera","/static/images/perro-pradera.jpg","Fotografía de perro")]
rows=[]
for name,path,description in checks:
    try:
        request=urllib.request.Request(base+path,headers={"User-Agent":"PatitasSiteCheck/1.0"})
        with urllib.request.urlopen(request,timeout=20) as response: rows.append({"comprobacion":name,"url":base+path,"estado_http":response.status,"resultado":"OK" if response.status==200 else "REVISAR","detalle":description})
    except urllib.error.HTTPError as exc: rows.append({"comprobacion":name,"url":base+path,"estado_http":exc.code,"resultado":"REVISAR","detalle":str(exc)})
    except Exception as exc: rows.append({"comprobacion":name,"url":base+path,"estado_http":"","resultado":"REVISAR","detalle":str(exc)})
with open("verificacion_sitio.csv","w",newline="",encoding="utf-8-sig") as f:
    writer=csv.DictWriter(f,fieldnames=("comprobacion","url","estado_http","resultado","detalle"));writer.writeheader();writer.writerows(rows)
print("\n".join(f"{r['resultado']} {r['url']} ({r['estado_http']})" for r in rows))
