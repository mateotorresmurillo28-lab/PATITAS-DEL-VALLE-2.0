# Patitas del Valle 2.0

Tienda y plataforma de servicios para mascotas en Cali, construida con Django 5.2. Esta carpeta es una versión independiente. Las cuentas de GitHub, Render y Neon no se han creado ni conectado.

## Funcionalidades incluidas

- Catálogo de productos, categorías y servicios con búsqueda y filtros.
- Registro, ingreso, cierre de sesión, activación por correo y recuperación de contraseña.
- Perfil y registro de mascotas.
- Carrito de sesión y pedido con validación de inventario dentro de una transacción; guarda precio y nombre históricos.
- Agenda de citas con horarios de lunes a sábado, de 8:00 a. m. a 5:00 p. m., bloques de media hora y una hora de anticipación.
- Administración Django y dashboard de métricas en `/gestion/`.
- Plantillas responsivas, páginas de error, pruebas pytest y archivos de preparación para Render/Neon.

## Requisitos

Python 3.13 (o versión compatible con Django 5.2), Git y PowerShell. SQLite queda como base local; Render se conecta a PostgreSQL de Neon mediante `DATABASE_URL`.

## Preparación local (PowerShell)

Abre una terminal en la carpeta del proyecto:

```powershell
Set-Location 'C:\desarrollo wed 2\PATITAS DEL VALLE 2.0'
py -3.13 --version
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Abre `.env` en Visual Studio Code y cambia `SECRET_KEY` por un valor largo y aleatorio. En desarrollo deja `DEBUG=True`. No compartas ni subas `.env`. El archivo se carga localmente con `python-dotenv`.

Aplica las migraciones incluidas, configura los roles y carga el contenido ficticio:

```powershell
python manage.py migrate
python manage.py configurar_roles
python manage.py cargar_demo
python manage.py createsuperuser
python manage.py promover_administrador TU_USUARIO  # solo si usarás un administrador distinto del superusuario
python manage.py runserver
```

Visita `http://127.0.0.1:8000/`. El registro env?a c?digos por SMTP en local o por la API HTTPS de Resend en Render; nunca muestra el c?digo en pantalla.

## Pruebas y evidencias

Después de instalar dependencias:

```powershell
python manage.py check
python manage.py test
python -m pytest
python -m pytest pruebas --junitxml=resultados.xml
python a_csv.py resultados.xml
```

`pruebas/matriz_casos.csv` contiene 22 casos propuestos. Sus estados permanecen en `PENDIENTE` hasta que se ejecuten. `informe_pruebas.csv` solo se genera desde un XML real de pytest; no se han anotado resultados ficticios.

## Variables de entorno

| Variable | Uso |
|---|---|
| `SECRET_KEY` | Secreto de Django. Obligatorio en producción; no lo publiques. |
| `DEBUG` | `True` local; `False` en Render. |
| `DATABASE_URL` | URL PostgreSQL de Neon; opcional local (SQLite por defecto). |
| `ALLOWED_HOSTS` | Hosts permitidos, separados por coma. Render añade `RENDER_EXTERNAL_HOSTNAME`. |
| `CSRF_TRUSTED_ORIGINS` | Orígenes HTTPS adicionales; Render agrega el host automático. |
| `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` | Servidor SMTP para correo local. Render gratuito usa la API de Resend. |
| `EMAIL_USE_TLS`, `EMAIL_TIMEOUT`, `DEFAULT_FROM_EMAIL`, `RESEND_API_KEY` | Transporte de correo, remitente y clave secreta de Resend. |
| `WEB_CONCURRENCY` | Número de workers Gunicorn; Render usa 2 por defecto. |

## Preparar y desplegar en Render + Neon

1. Instala Git y configura tu nombre y correo con `git config --global user.name "Tu nombre"` y `git config --global user.email "tu-correo"`.
2. Revisa `git status --short` y `git check-ignore .env .venv db.sqlite3`. Confirma que `.env`, `.venv` y la base local no aparecen entre archivos por subir.
3. Crea un repositorio vacío en GitHub. En esta carpeta ejecuta `git init`, `git add .`, `git status`, `git commit -m "Preparar Patitas del Valle 2.0"`, `git branch -M main`, `git remote add origin https://github.com/TU-USUARIO/TU-REPOSITORIO.git` y `git push -u origin main`. Sustituye el remoto por la dirección real de tu repositorio.
4. En Neon crea un proyecto PostgreSQL y copia su cadena de conexión desde el panel de conexión. Trátala como una contraseña. No la pegues en archivos ni en el chat.
5. En Render importa el repositorio de GitHub como **Web Service**. El `render.yaml` configura `bash build.sh` y Gunicorn. Revisa las variables detectadas antes de crear el servicio.
6. En Render agrega `DATABASE_URL` con la conexi?n directa de Neon (sin `-pooler` porque el script aplica migraciones). Configura `RESEND_API_KEY` para enviar c?digos por HTTPS; Render gratuito bloquea SMTP saliente. Define `DEFAULT_FROM_EMAIL`, `DJANGO_SUPERUSER_USERNAME`, `DJANGO_SUPERUSER_EMAIL` y `DJANGO_SUPERUSER_PASSWORD` como variables secretas. `SECRET_KEY` se genera desde `render.yaml`; verifica que `DEBUG=False`.
7. Inicia el despliegue y revisa los logs de instalación, migraciones, `collectstatic` y arranque de Gunicorn. Configura roles y un superusuario en la consola de Render (`python manage.py configurar_roles` y `python manage.py createsuperuser`); no guardes la contraseña como un valor versionado.
8. Ejecuta `python revisar_despliegue.py` en un entorno con variables de producción para obtener `revision_despliegue.csv`. Después ejecuta `python verificar_sitio.py https://TU-SERVICIO.onrender.com` para generar `verificacion_sitio.csv`.

Render puede suspender servicios gratuitos y el disco local puede ser efímero. Las imágenes cargadas en el disco del servicio no son almacenamiento permanente; utiliza un proveedor de medios persistente (por ejemplo, almacenamiento de objetos) antes de depender de imágenes subidas por clientes. La base de datos Neon persiste separadamente, sujeta a los límites y políticas vigentes del plan.

## Actualizaciones

```powershell
git add .
git commit -m "Describe el cambio"
git push
```

Render vuelve a construir el servicio al detectar cambios en la rama conectada. Si cambias modelos, ejecuta `python manage.py makemigrations`, revisa los archivos de migración y súbelos junto con el código.

## Estado de comprobación

El entorno de trabajo no permitió iniciar `python.exe`/`py.exe` al preparar estos archivos. Por eso todavía no se han instalado dependencias, generado migraciones de desarrollo, ejecutado `manage.py check`, pytest, los scripts CSV ni publicado en GitHub/Neon/Render. Los resultados se deben completar en un equipo con Python funcionando antes de considerar terminado el despliegue.


Las fotos de portada, categorías y servicios están guardadas en `static/images` y se usan como material de muestra. Fotos referenciales de Unsplash: [perro en pradera](https://unsplash.com/photos/a-close-up-of-a-dog-sitting-in-the-grass-Brl_nIVPkb0), [gato naranja](https://unsplash.com/ja/%E5%86%99%E7%9C%9F/%E3%82%AA%E3%83%AC%E3%83%B3%E3%82%B8%E3%81%A8%E7%99%BD%E3%81%AE%E3%81%B6%E3%81%A1%E7%8C%AB-ng9yenZfeuI), [peluquería canina](https://unsplash.com/photos/a-small-white-dog-being-cut-with-a-pair-of-scissors-LpK2xddrElI).

## Despliegue gratuito con Render y Neon

El `render.yaml` define un Web Service Free en Ohio, ejecuta `bash build.sh` y arranca Gunicorn. `build.sh` aplica migraciones, configura los roles, crea el superusuario si se definieron sus variables y re?ne est?ticos. Neon debe estar en una regi?n cercana; usa su cadena directa con `sslmode=require` y mantenla solo en `DATABASE_URL` de Render.

Render Free bloquea los puertos SMTP 25, 465 y 587. Para correos de verificaci?n en ese servicio, configura `RESEND_API_KEY` y `DEFAULT_FROM_EMAIL`; la aplicaci?n usa la API HTTPS de Resend. El remitente de prueba `onboarding@resend.dev` solo permite entregar al correo propietario de la cuenta de Resend. Para enviar a otras personas, verifica un dominio propio y configura un remitente de ese dominio. Nunca subas `.env` ni claves de servicio.
