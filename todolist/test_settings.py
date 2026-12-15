import os
import subprocess
import sys


def test_production_settings_and_host_validation():
    env = dict(os.environ, DJANGO_SETTINGS_MODULE='todolist.settings.production',
               DEBUG='True', ALLOWED_HOSTS='localhost',
               SECRET_KEY='local-test-only', DATABASE_URL='sqlite:///:memory:')
    subprocess.run([sys.executable, '-c', '''
import django
django.setup()
from django.conf import settings
from django.test import Client
assert settings.DEBUG is False
assert settings.ALLOWED_HOSTS == ['localhost']
client = Client()
assert client.get('/todolists/', secure=True, HTTP_HOST='localhost').status_code == 401
assert client.get('/todolists/', secure=True, HTTP_HOST='other.example').status_code == 400
assert client.get('/todolists/', HTTP_HOST='localhost').status_code == 301
'''], env=env, check=True)
