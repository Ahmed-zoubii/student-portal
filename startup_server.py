import os
import secrets
import string
import random
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'student_portal.settings')

import django
django.setup()

from django.contrib.auth.models import User


alphabet = string.ascii_letters + string.digits + string.punctuation
password = ''.join(secrets.choice(alphabet) for _ in range(9))
username = f'admin_{random.randint(1, 1000)}'


User.objects.create_superuser(username=username, password=password)
print(f"Superuser username: {username} and password: {password}")
