#!/bin/bash

cd /code

echo "Running migrations..."
python manage.py migrate --noinput

echo "Collecting static files..."
python manage.py collectstatic --noinput

echo "Creating superuser..."
python startup_server.py

echo "Starting Gunicorn..."
exec gunicorn student_portal.wsgi:application --bind 0.0.0.0:8010 --workers 3