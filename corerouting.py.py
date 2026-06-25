from django.urls import re_path
from .consumers import LocalCallSignalingConsumer

websocket_urlpatterns = [
    re_path(r'ws/call/(?P<room_name>\w+)/$', LocalCallSignalingConsumer.as_asgi()),
]