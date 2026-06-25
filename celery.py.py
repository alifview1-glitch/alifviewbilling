import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'alif_view.settings')
app = Celery('alif_view')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()