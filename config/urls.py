"""
URL configuration for evacuation route backend.

PROTOTYPE 1: Structure only - No actual view implementations.
"""

from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # API v1
    path('api/v1/hazards/', include('apps.hazards.urls')),
    path('api/v1/routing/', include('apps.routing.urls')),
    path('api/v1/sync/', include('apps.mobile_sync.urls')),
    path('api/v1/mdrrmo/', include('apps.mdrrmo.urls')),
]
