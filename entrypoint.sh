#!/bin/sh

echo "Waiting for postgres..."

while ! nc -z db 5432; do
  sleep 1
done

echo "Postgres started"

python manage.py migrate

echo "Loading initial data..."
python manage.py load_data || true

echo "Creating superuser..."

python manage.py shell << EOF
from django.contrib.auth.models import User

username = "admin"
email = "admin@example.com"
password = "admin123"

if not User.objects.filter(username=username).exists():
    User.objects.create_superuser(username, email, password)
    print("Superuser created")
else:
    print("Superuser already exists")
EOF

echo "Starting server..."
python manage.py runserver 0.0.0.0:8000

