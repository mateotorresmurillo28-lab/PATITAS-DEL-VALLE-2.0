#!/usr/bin/env bash
set -o errexit
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py configurar_roles
python manage.py crear_superusuario_entorno
python manage.py collectstatic --noinput
